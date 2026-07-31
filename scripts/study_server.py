#!/usr/bin/env python3
"""Minimal local server for the pilot study.

This server is intentionally small and dependency-free. It serves the repository
and accepts pseudonymous response payloads at POST /api/responses. It is suitable
for a supervised local pilot, not an internet-facing human-subjects deployment.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import posixpath
import re
import secrets
import sys
import tempfile
from datetime import UTC, datetime
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY_ROOT / "src"))

from judgment_geometry.io import read_trials  # noqa: E402


MAX_BODY_BYTES = 2_000_000
SAFE_ID = re.compile(r"^[A-Za-z0-9_-]{8,128}$")
SAFE_COHORTS = {"design_trained", "novice", "unspecified"}
SAFE_RESPONSE_CHOICES = {"left", "right", "tie", "skip"}
SAFE_PAID_EXPERIENCE = {"none", "under_one", "one_plus", "prefer_not"}
SAFE_FORMAL_EXPERIENCE = {"none", "under_two", "two_plus", "prefer_not"}
ATTENTION_EXPECTED = {"attention-01": "right", "attention-02": "left"}


def utc_now() -> str:
    return datetime.now(UTC).isoformat()


def derive_cohort(paid_experience: str, formal_experience: str) -> str:
    if paid_experience == "one_plus" or formal_experience == "two_plus":
        return "design_trained"
    if (
        paid_experience in {"none", "under_one"}
        and formal_experience in {"none", "under_two"}
    ):
        return "novice"
    return "unspecified"


def validate_payload(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("payload must be a JSON object")

    responses = value.get("responses")
    if not isinstance(responses, list) or not responses:
        raise ValueError("responses must be a non-empty array")
    if len(responses) > 2_000:
        raise ValueError("response count exceeds the pilot limit")

    session_id = value.get("session_id", value.get("sessionId", ""))
    if not isinstance(session_id, str) or not SAFE_ID.fullmatch(session_id):
        raise ValueError("session_id must contain 8-128 safe characters")

    clean_responses: list[dict[str, Any]] = []
    seen_trial_ids: set[str] = set()
    for index, response in enumerate(responses):
        if not isinstance(response, dict):
            raise ValueError(f"responses[{index}] must be an object")
        trial_id = response.get("trial_id", response.get("trialId"))
        if not isinstance(trial_id, (str, int)):
            raise ValueError(f"responses[{index}] is missing trial_id")
        trial_id = str(trial_id)
        if not trial_id or len(trial_id) > 256:
            raise ValueError(f"responses[{index}] has an invalid trial_id")
        if trial_id in seen_trial_ids:
            raise ValueError(f"duplicate trial_id in response batch: {trial_id}")
        seen_trial_ids.add(trial_id)
        choice = response.get("choice")
        if choice not in SAFE_RESPONSE_CHOICES:
            raise ValueError(f"responses[{index}] has an invalid choice")

        cleaned: dict[str, Any] = {"trial_id": trial_id, "choice": choice}
        for source, target in (
            ("response_ms", "response_ms"),
            ("responseMs", "response_ms"),
            ("sequence", "sequence"),
            ("confidence", "confidence"),
        ):
            if source not in response or target in cleaned:
                continue
            raw_number = response[source]
            if target in {"response_ms", "sequence"} and (
                isinstance(raw_number, bool) or not isinstance(raw_number, int)
            ):
                raise ValueError(
                    f"responses[{index}].{source} must be an integer"
                )
            if isinstance(raw_number, bool) or not isinstance(
                raw_number, (int, float)
            ):
                raise ValueError(f"responses[{index}].{source} must be numeric")
            number = float(raw_number)
            if not math.isfinite(number):
                raise ValueError(f"responses[{index}].{source} must be finite")
            if target == "response_ms" and not 0 <= number <= 3_600_000:
                raise ValueError(f"responses[{index}].response_ms is out of range")
            if target == "confidence" and not 0 <= number <= 1:
                raise ValueError(f"responses[{index}].confidence must be in [0, 1]")
            if target == "sequence" and (number < 0 or not number.is_integer()):
                raise ValueError(f"responses[{index}].sequence must be a non-negative integer")
            cleaned[target] = (
                int(number) if target in {"response_ms", "sequence"} else number
            )
        if "noticed" in response:
            if not isinstance(response["noticed"], bool):
                raise ValueError(f"responses[{index}].noticed must be boolean")
            cleaned["noticed"] = response["noticed"]
        clean_responses.append(cleaned)

    version = value.get("schema_version")
    if version != "1.0":
        raise ValueError(f"unsupported schema_version: {version!r}")
    submitted_cohort = value.get("cohort", "unspecified")
    if submitted_cohort not in SAFE_COHORTS:
        raise ValueError(f"cohort must be one of {sorted(SAFE_COHORTS)}")
    paid_experience = value.get("paid_experience")
    formal_experience = value.get("formal_experience")
    if (paid_experience is None) != (formal_experience is None):
        raise ValueError(
            "paid_experience and formal_experience must be supplied together"
        )
    if paid_experience is not None:
        if paid_experience not in SAFE_PAID_EXPERIENCE:
            raise ValueError("paid_experience is invalid")
        if formal_experience not in SAFE_FORMAL_EXPERIENCE:
            raise ValueError("formal_experience is invalid")
        cohort = derive_cohort(paid_experience, formal_experience)
    else:
        cohort = submitted_cohort

    sanitized: dict[str, Any] = {
        "schema_version": "1.0",
        "session_id": session_id,
        "cohort": cohort,
        "responses": clean_responses,
        "received_at": utc_now(),
    }
    if paid_experience is not None:
        sanitized["paid_experience"] = paid_experience
        sanitized["formal_experience"] = formal_experience
    adult = value.get("eligibility_adult")
    if adult is not None:
        if not isinstance(adult, bool):
            raise ValueError("eligibility_adult must be boolean")
        sanitized["eligibility_adult"] = adult
    for key in (
        "study_version",
        "started_at",
        "completed_at",
        "manifest_sha256",
        "consent_version",
        "consented_at",
    ):
        candidate = value.get(key)
        if candidate is not None:
            if not isinstance(candidate, str) or len(candidate) > 256:
                raise ValueError(f"{key} must be a short string")
            sanitized[key] = candidate

    raw_checks = value.get("quality_checks", [])
    if not isinstance(raw_checks, list) or len(raw_checks) > len(ATTENTION_EXPECTED):
        raise ValueError("quality_checks must be a short array")
    clean_checks: list[dict[str, Any]] = []
    seen_checks: set[str] = set()
    for index, check in enumerate(raw_checks):
        if not isinstance(check, dict):
            raise ValueError(f"quality_checks[{index}] must be an object")
        check_id = check.get("check_id")
        choice = check.get("choice")
        if check_id not in ATTENTION_EXPECTED or check_id in seen_checks:
            raise ValueError(f"quality_checks[{index}] has an invalid check_id")
        if choice not in {"left", "right"}:
            raise ValueError(f"quality_checks[{index}] has an invalid choice")
        seen_checks.add(check_id)
        cleaned_check: dict[str, Any] = {
            "check_id": check_id,
            "choice": choice,
            "expected_choice": ATTENTION_EXPECTED[check_id],
            "passed": choice == ATTENTION_EXPECTED[check_id],
        }
        for key in ("response_ms", "sequence"):
            if key in check:
                number = check[key]
                if (
                    isinstance(number, bool)
                    or not isinstance(number, int)
                    or not math.isfinite(float(number))
                    or number < 0
                ):
                    raise ValueError(f"quality_checks[{index}].{key} is invalid")
                cleaned_check[key] = int(number)
        clean_checks.append(cleaned_check)
    sanitized["quality_checks"] = clean_checks
    return sanitized


def atomic_json_write(destination: Path, payload: dict[str, Any]) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(
        dir=destination.parent,
        prefix=".response-",
        suffix=".json.tmp",
    )
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary_name, destination)
    except Exception:
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise


def load_manifest_registry(
    manifest_path: Path,
) -> tuple[str, dict[str, str]]:
    """Return the raw-byte digest and trial-to-assignment-arm registry."""

    raw = manifest_path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    registry: dict[str, str] = {}
    for trial in read_trials(manifest_path):
        trial_id = trial.trial_id
        assignment_arm = trial.assignment_arm or trial.evaluator_id
        if trial_id in registry:
            raise ValueError(f"manifest contains duplicate trial_id {trial_id!r}")
        registry[trial_id] = assignment_arm
    if not registry:
        raise ValueError("manifest contains no trials")
    return digest, registry


def renderer_bundle_sha256(root: Path) -> str:
    """Hash the exact browser sources that determine trial presentation."""

    digest = hashlib.sha256()
    for relative in (
        "web/render_contract.js",
        "web/study_logic.js",
        "web/app.js",
        "web/styles.css",
    ):
        source = root / relative
        digest.update(relative.encode("utf-8"))
        digest.update(b"\0")
        digest.update(source.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def handler_factory(root: Path, response_dir: Path):
    manifest_path = root / "data" / "trials.json"

    class StudyHandler(SimpleHTTPRequestHandler):
        server_version = "JudgmentGeometryPilot/0.1"

        @staticmethod
        def _normalized_request_path(raw_path: str) -> str:
            path = urlsplit(raw_path).path
            for _ in range(3):
                decoded = unquote(path)
                if decoded == path:
                    break
                path = decoded
            return "/" + posixpath.normpath(path).lstrip("/")

        @classmethod
        def _is_public_path(cls, raw_path: str) -> bool:
            path = cls._normalized_request_path(raw_path)
            return (
                path == "/web"
                or path.startswith("/web/")
                or path in {"/data/trials.json", "/data/trials.jsonl"}
            )

        def __init__(self, *args: Any, **kwargs: Any) -> None:
            super().__init__(*args, directory=str(root), **kwargs)

        def _send_json(self, status: HTTPStatus, payload: dict[str, Any]) -> None:
            body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:  # noqa: N802 - stdlib handler API
            request_path = self._normalized_request_path(self.path)
            if request_path == "/api/health":
                self._send_json(
                    HTTPStatus.OK,
                    {"ok": True, "service": "judgment-geometry-pilot"},
                )
                return
            if request_path == "/":
                self.send_response(HTTPStatus.FOUND)
                self.send_header("Location", "/web/")
                self.end_headers()
                return
            if not self._is_public_path(self.path):
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})
                return
            super().do_GET()

        def do_HEAD(self) -> None:  # noqa: N802 - stdlib handler API
            if not self._is_public_path(self.path):
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})
                return
            super().do_HEAD()

        def do_POST(self) -> None:  # noqa: N802 - stdlib handler API
            if self.path != "/api/responses":
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})
                return
            content_type = self.headers.get("Content-Type", "")
            if content_type.split(";", 1)[0].strip().lower() != "application/json":
                self._send_json(
                    HTTPStatus.UNSUPPORTED_MEDIA_TYPE,
                    {"error": "Content-Type must be application/json"},
                )
                return

            raw_length = self.headers.get("Content-Length")
            try:
                length = int(raw_length or "")
            except ValueError:
                self._send_json(
                    HTTPStatus.LENGTH_REQUIRED,
                    {"error": "valid Content-Length required"},
                )
                return
            if length <= 0 or length > MAX_BODY_BYTES:
                self._send_json(
                    HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
                    {"error": "payload size is outside the pilot limit"},
                )
                return

            try:
                raw = self.rfile.read(length)
                decoded = json.loads(raw)
                payload = validate_payload(decoded)
                if payload.get("eligibility_adult") is not True:
                    raise ValueError("adult eligibility confirmation is required")
                if not payload.get("consent_version") or not payload.get(
                    "consented_at"
                ):
                    raise ValueError("consent version and time are required")
                if "paid_experience" not in payload:
                    raise ValueError(
                        "coarse paid and formal experience bands are required"
                    )
                if not manifest_path.is_file():
                    raise ValueError("server trial manifest is unavailable")
                expected_manifest_hash, trial_registry = load_manifest_registry(
                    manifest_path
                )
                supplied_manifest_hash = payload.get("manifest_sha256")
                if supplied_manifest_hash != expected_manifest_hash:
                    raise ValueError("manifest_sha256 does not match server trials")
                assignment_arms: set[str] = set()
                for response in payload["responses"]:
                    trial_id = response["trial_id"]
                    if trial_id not in trial_registry:
                        raise ValueError(
                            f"response references unknown trial_id {trial_id!r}"
                        )
                    assignment_arms.add(trial_registry[trial_id])
                if len(assignment_arms) != 1:
                    raise ValueError("responses must belong to one assignment arm")
                payload["assignment_arm"] = assignment_arms.pop()
                payload["renderer_bundle_sha256"] = renderer_bundle_sha256(
                    root
                )
                receipt = secrets.token_urlsafe(12)
                timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S.%fZ")
                destination = response_dir / (
                    f"{timestamp}_{payload['session_id']}_{receipt}.json"
                )
                atomic_json_write(destination, payload)
            except (
                UnicodeDecodeError,
                json.JSONDecodeError,
                KeyError,
                TypeError,
                ValueError,
            ) as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return
            except OSError:
                self._send_json(
                    HTTPStatus.INTERNAL_SERVER_ERROR,
                    {"error": "response could not be stored"},
                )
                return

            self._send_json(
                HTTPStatus.CREATED,
                {"ok": True, "receipt": receipt, "received_at": payload["received_at"]},
            )

        def end_headers(self) -> None:
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Frame-Options", "DENY")
            # The controlled renderer sets per-trial CSS variables through the
            # CSSOM; inline style permission is limited to styles, never scripts.
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; script-src 'self'; "
                "style-src 'self' 'unsafe-inline'; "
                "img-src 'self' data:; connect-src 'self'; object-src 'none'; "
                "base-uri 'none'; frame-ancestors 'none'; form-action 'self'",
            )
            self.send_header(
                "Permissions-Policy",
                "camera=(), microphone=(), geolocation=(), payment=()",
            )
            super().end_headers()

        def log_message(self, format: str, *args: Any) -> None:
            # Deliberately omit the default client-address field from pilot logs.
            print(f"[{utc_now()}] {format % args}")

    return StudyHandler


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=8000, type=int)
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="directory to serve",
    )
    parser.add_argument(
        "--response-dir",
        type=Path,
        default=Path("data/responses"),
        help="dedicated directory for pseudonymous response JSON",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    root = args.root.resolve()
    response_dir = args.response_dir
    if not response_dir.is_absolute():
        response_dir = root / response_dir
    response_dir = response_dir.resolve()
    public_web = (root / "web").resolve()
    public_data = (root / "data").resolve()
    if response_dir in {root, public_data} or response_dir in root.parents:
        raise SystemExit("--response-dir must be a dedicated subdirectory")
    if response_dir == public_web or public_web in response_dir.parents:
        raise SystemExit("--response-dir cannot be inside the public web directory")
    response_dir_was_missing = not response_dir.exists()
    response_dir.mkdir(parents=True, exist_ok=True)
    if response_dir_was_missing:
        response_dir.chmod(0o700)

    server = ThreadingHTTPServer(
        (args.host, args.port),
        handler_factory(root, response_dir),
    )
    print(f"Study: http://{args.host}:{args.port}/web/")
    print(f"Responses: {response_dir}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
