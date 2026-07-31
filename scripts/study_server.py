#!/usr/bin/env python3
"""Minimal local server for the pilot study.

This server is intentionally small and dependency-free. It serves the repository
and accepts de-identified response payloads at POST /api/responses. It is suitable
for a supervised local pilot, not an internet-facing human-subjects deployment.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import posixpath
import re
import secrets
import tempfile
from datetime import UTC, datetime
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit


MAX_BODY_BYTES = 2_000_000
SAFE_ID = re.compile(r"^[A-Za-z0-9_-]{8,128}$")
SAFE_COHORTS = {"design_trained", "novice", "unspecified"}
SAFE_RESPONSE_CHOICES = {"left", "right", "tie", "skip"}


def utc_now() -> str:
    return datetime.now(UTC).isoformat()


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
    for index, response in enumerate(responses):
        if not isinstance(response, dict):
            raise ValueError(f"responses[{index}] must be an object")
        trial_id = response.get("trial_id", response.get("trialId"))
        if not isinstance(trial_id, (str, int)):
            raise ValueError(f"responses[{index}] is missing trial_id")
        trial_id = str(trial_id)
        if not trial_id or len(trial_id) > 256:
            raise ValueError(f"responses[{index}] has an invalid trial_id")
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
            if isinstance(raw_number, bool) or not isinstance(raw_number, (int, float)):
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
            cleaned[target] = int(number) if target in {"response_ms", "sequence"} else number
        if "noticed" in response:
            if not isinstance(response["noticed"], bool):
                raise ValueError(f"responses[{index}].noticed must be boolean")
            cleaned["noticed"] = response["noticed"]
        clean_responses.append(cleaned)

    cohort = value.get("cohort", "unspecified")
    if cohort not in SAFE_COHORTS:
        raise ValueError(f"cohort must be one of {sorted(SAFE_COHORTS)}")

    sanitized: dict[str, Any] = {
        "schema_version": str(value.get("schema_version", "1.0"))[:32],
        "session_id": session_id,
        "cohort": cohort,
        "responses": clean_responses,
        "received_at": utc_now(),
    }
    for key in ("study_version", "started_at", "completed_at", "manifest_hash"):
        candidate = value.get(key)
        if candidate is not None:
            if not isinstance(candidate, str) or len(candidate) > 256:
                raise ValueError(f"{key} must be a short string")
            sanitized[key] = candidate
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


def handler_factory(root: Path, response_dir: Path):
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
            self.send_header("Cache-Control", "no-store")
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
                receipt = secrets.token_urlsafe(12)
                timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S.%fZ")
                destination = response_dir / (
                    f"{timestamp}_{payload['session_id']}_{receipt}.json"
                )
                atomic_json_write(destination, payload)
            except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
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
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Frame-Options", "DENY")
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
        help="directory for de-identified response JSON",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    root = args.root.resolve()
    response_dir = args.response_dir
    if not response_dir.is_absolute():
        response_dir = root / response_dir
    response_dir = response_dir.resolve()
    response_dir.mkdir(parents=True, exist_ok=True)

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
