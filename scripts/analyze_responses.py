#!/usr/bin/env python3
"""Normalize pilot response files and produce a descriptive quality report."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import os
import re
import statistics
import sys
import tempfile
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
import platform
from typing import Any, Iterable


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY_ROOT / "src"))

from judgment_geometry.io import read_trials  # noqa: E402


SAFE_SESSION_ID = re.compile(r"^[A-Za-z0-9_-]{8,128}$")
SAFE_CHOICES = {"left", "right", "tie", "skip"}
SAFE_PAID_EXPERIENCE = {"none", "under_one", "one_plus", "prefer_not"}
SAFE_FORMAL_EXPERIENCE = {"none", "under_two", "two_plus", "prefer_not"}
ATTENTION_EXPECTED = {"attention-01": "right", "attention-02": "left"}


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def source_tree_sha256() -> str:
    digest = hashlib.sha256()
    sources = [
        Path(__file__).resolve(),
        *sorted((REPOSITORY_ROOT / "src" / "judgment_geometry").glob("*.py")),
    ]
    for source in sources:
        relative = source.relative_to(REPOSITORY_ROOT).as_posix()
        digest.update(relative.encode("utf-8"))
        digest.update(b"\0")
        digest.update(source.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def first(value: dict[str, Any], *names: str, default: Any = None) -> Any:
    for name in names:
        if name in value:
            return value[name]
    return default


def load_trial_metadata(path: Path | None) -> dict[str, dict[str, Any]]:
    if path is None:
        return {}
    if not path.is_file():
        raise FileNotFoundError(f"trial manifest does not exist: {path}")
    output: dict[str, dict[str, Any]] = {}
    for parsed_trial in read_trials(path):
        value = parsed_trial.to_dict()
        normalized_id = parsed_trial.trial_id
        if normalized_id in output:
            raise ValueError(f"duplicate trial_id in manifest: {normalized_id}")
        value["_logical_key"] = logical_trial_key(value)
        output[normalized_id] = value

    if not output:
        raise ValueError("trial manifest contains no valid trials")

    logical_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for trial in output.values():
        logical_groups[str(trial["_logical_key"])].append(trial)
    for group in logical_groups.values():
        group.sort(key=lambda item: (int(item.get("repetition", 0)), item["trial_id"]))
        original = str(group[0]["trial_id"])
        for trial in group[1:]:
            trial["_repeat_of"] = original
    return output


def logical_trial_key(trial: dict[str, Any]) -> str:
    intervention = trial.get("intervention", {})
    context = trial.get("left_context", {})
    values = (
        trial.get("assignment_arm", trial.get("evaluator_id", "")),
        trial.get("anchor_id", ""),
        context.get("publication", "") if isinstance(context, dict) else "",
        trial.get("criterion", ""),
        intervention.get("variable", "") if isinstance(intervention, dict) else "",
        intervention.get("low_value", "") if isinstance(intervention, dict) else "",
        intervention.get("high_value", "") if isinstance(intervention, dict) else "",
    )
    return "|".join(str(value) for value in values)


def derive_cohort(paid_experience: str, formal_experience: str) -> str:
    if paid_experience == "one_plus" or formal_experience == "two_plus":
        return "design_trained"
    if (
        paid_experience in {"none", "under_one"}
        and formal_experience in {"none", "under_two"}
    ):
        return "novice"
    return "unspecified"


def iter_session_files(directory: Path) -> Iterable[Path]:
    if not directory.exists():
        raise FileNotFoundError(f"response directory does not exist: {directory}")
    return sorted(path for path in directory.glob("*.json") if path.is_file())


def normalize_sessions(
    response_dir: Path,
    trial_metadata: dict[str, dict[str, Any]],
    *,
    expected_manifest_sha256: str | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    sessions: list[dict[str, Any]] = []
    rows: list[dict[str, Any]] = []
    session_index: dict[str, dict[str, Any]] = {}

    for path in iter_session_files(response_dir):
        payload = read_json(path)
        if not isinstance(payload, dict):
            raise ValueError(f"{path}: root must be an object")
        if payload.get("schema_version") != "1.0":
            raise ValueError(f"{path}: unsupported or missing schema_version")
        session_id = str(first(payload, "session_id", "sessionId", default=""))
        if not SAFE_SESSION_ID.fullmatch(session_id):
            raise ValueError(f"{path}: invalid session_id")
        if expected_manifest_sha256 is not None:
            supplied_hash = payload.get("manifest_sha256")
            if supplied_hash != expected_manifest_sha256:
                raise ValueError(f"{path}: manifest_sha256 mismatch")
        if session_id in session_index:
            session_index[session_id]["duplicate_files_skipped"] += 1
            continue

        responses = payload.get("responses", [])
        if not isinstance(responses, list):
            raise ValueError(f"{path}: responses must be an array")
        cohort = payload.get("cohort", "unspecified")
        if cohort not in {"design_trained", "novice", "unspecified"}:
            raise ValueError(f"{path}: invalid cohort")
        eligibility_adult = payload.get("eligibility_adult")
        if eligibility_adult is not True:
            raise ValueError(f"{path}: adult eligibility must be true")
        paid_experience = payload.get("paid_experience")
        formal_experience = payload.get("formal_experience")
        if (paid_experience is None) != (formal_experience is None):
            raise ValueError(f"{path}: incomplete experience bands")
        if paid_experience is not None:
            if paid_experience not in SAFE_PAID_EXPERIENCE:
                raise ValueError(f"{path}: invalid paid_experience")
            if formal_experience not in SAFE_FORMAL_EXPERIENCE:
                raise ValueError(f"{path}: invalid formal_experience")
            derived_cohort = derive_cohort(
                paid_experience, formal_experience
            )
            if cohort != derived_cohort:
                raise ValueError(f"{path}: cohort does not match experience bands")
        else:
            raise ValueError(f"{path}: human record is missing experience bands")
        if (
            not isinstance(payload.get("consent_version"), str)
            or not payload.get("consent_version")
            or not isinstance(payload.get("consented_at"), str)
            or not payload.get("consented_at")
        ):
            raise ValueError(f"{path}: human record is missing consent linkage")
        study_version = payload.get("study_version")
        if study_version is not None and (
            not isinstance(study_version, str) or len(study_version) > 256
        ):
            raise ValueError(f"{path}: invalid study_version")
        quality_checks = payload.get("quality_checks", [])
        if not isinstance(quality_checks, list):
            raise ValueError(f"{path}: quality_checks must be an array")
        seen_check_ids: set[str] = set()
        submitted_attention_correct = 0
        for check_index, check in enumerate(quality_checks):
            if not isinstance(check, dict):
                raise ValueError(
                    f"{path}: quality check {check_index} must be an object"
                )
            check_id = check.get("check_id")
            choice = check.get("choice")
            if check_id not in ATTENTION_EXPECTED or check_id in seen_check_ids:
                raise ValueError(f"{path}: invalid quality check id")
            if choice not in {"left", "right"}:
                raise ValueError(f"{path}: invalid quality check choice")
            for integer_field in ("response_ms", "sequence"):
                number = check.get(integer_field)
                if number is not None and (
                    isinstance(number, bool)
                    or not isinstance(number, int)
                    or number < 0
                ):
                    raise ValueError(
                        f"{path}: invalid quality check {integer_field}"
                    )
            seen_check_ids.add(check_id)
            submitted_attention_correct += int(
                choice == ATTENTION_EXPECTED[check_id]
            )
        session_record = {
            "session_id": session_id,
            "cohort": cohort,
            "paid_experience": paid_experience,
            "formal_experience": formal_experience,
            "study_version": study_version,
            "manifest_sha256": payload.get("manifest_sha256"),
            "renderer_bundle_sha256": payload.get(
                "renderer_bundle_sha256"
            ),
            "response_count": len(responses),
            "received_at": payload.get("received_at"),
            "source_file": path.name,
            "duplicate_files_skipped": 0,
            "submitted_attention_correct": submitted_attention_correct,
            "submitted_attention_total": len(quality_checks),
        }
        sessions.append(session_record)
        session_index[session_id] = session_record

        seen_trial_ids: set[str] = set()
        session_assignment_arm: str | None = None
        for sequence, response in enumerate(responses):
            if not isinstance(response, dict):
                raise ValueError(f"{path}: response {sequence} must be an object")
            trial_id = str(first(response, "trial_id", "trialId", "id", default=""))
            if trial_id in seen_trial_ids:
                raise ValueError(f"{path}: duplicate trial_id {trial_id!r}")
            seen_trial_ids.add(trial_id)
            metadata = trial_metadata.get(trial_id, {})
            if not metadata:
                raise ValueError(f"{path}: unknown trial_id {trial_id!r}")
            raw_rt = first(
                response,
                "response_ms",
                "responseMs",
                "reaction_time_ms",
                "reactionTime",
            )
            if raw_rt is None:
                response_ms = None
            elif (
                isinstance(raw_rt, bool)
                or not isinstance(raw_rt, int)
                or not 0 <= raw_rt <= 3_600_000
            ):
                raise ValueError(f"{path}: invalid response_ms for {trial_id}")
            else:
                response_ms = raw_rt
            intervention = metadata.get("intervention", {})
            context = metadata.get("left_context", {})
            assignment_arm = metadata.get("assignment_arm")
            if assignment_arm is not None and (
                not isinstance(assignment_arm, str) or not assignment_arm
            ):
                raise ValueError(
                    f"{path}: invalid assignment_arm for {trial_id}"
                )
            if assignment_arm is not None:
                if session_assignment_arm is None:
                    session_assignment_arm = assignment_arm
                elif session_assignment_arm != assignment_arm:
                    raise ValueError(
                        f"{path}: responses mix assignment arms"
                    )
            positive_on_left = (
                intervention.get("positive_on_left")
                if isinstance(intervention, dict)
                else None
            )
            choice = response.get("choice")
            if choice not in SAFE_CHOICES:
                raise ValueError(f"{path}: invalid choice for {trial_id}")
            submitted_sequence = response.get("sequence", sequence)
            if (
                isinstance(submitted_sequence, bool)
                or not isinstance(submitted_sequence, int)
                or submitted_sequence < 0
            ):
                raise ValueError(f"{path}: invalid sequence for {trial_id}")
            noticed = response.get("noticed")
            if noticed is not None and not isinstance(noticed, bool):
                raise ValueError(f"{path}: invalid noticed value for {trial_id}")
            confidence = response.get("confidence")
            if confidence is not None and (
                isinstance(confidence, bool)
                or not isinstance(confidence, (int, float))
                or not math.isfinite(float(confidence))
                or not 0 <= confidence <= 1
            ):
                raise ValueError(f"{path}: invalid confidence for {trial_id}")
            preference_high = None
            if choice in {"left", "right"} and isinstance(positive_on_left, bool):
                preference_high = (
                    choice == "left" if positive_on_left else choice == "right"
                )
            rows.append(
                {
                    "session_id": session_id,
                    "evaluator_id": session_id,
                    "assignment_arm": assignment_arm,
                    "cohort": session_record["cohort"],
                    "study_version": session_record["study_version"],
                    "manifest_sha256": session_record["manifest_sha256"],
                    "sequence": submitted_sequence,
                    "trial_id": trial_id,
                    "choice": choice,
                    "preference_high": preference_high,
                    "positive_on_left": positive_on_left,
                    "response_ms": response_ms,
                    "noticed": noticed,
                    "confidence": confidence,
                    "criterion": metadata.get("criterion"),
                    "context": (
                        context.get("publication")
                        if isinstance(context, dict)
                        else None
                    ),
                    "intervention": (
                        intervention.get("variable")
                        if isinstance(intervention, dict)
                        else None
                    ),
                    "repeat_of": metadata.get("_repeat_of"),
                    "attention_check": bool(
                        first(
                            metadata,
                            "attention_check",
                            "attentionCheck",
                            default=False,
                        )
                    ),
                    "expected_choice": first(
                        metadata,
                        "expected_choice",
                        "expectedChoice",
                    ),
                }
            )
        session_record["assignment_arm"] = session_assignment_arm
        supplied_assignment_arm = payload.get("assignment_arm")
        if supplied_assignment_arm is not None and (
            supplied_assignment_arm != session_assignment_arm
        ):
            raise ValueError(f"{path}: assignment_arm does not match manifest")
    return sessions, rows


def summarize(
    sessions: list[dict[str, Any]],
    rows: list[dict[str, Any]],
) -> dict[str, Any]:
    response_times = [
        row["response_ms"]
        for row in rows
        if isinstance(row["response_ms"], (int, float)) and row["response_ms"] >= 0
    ]
    choices = Counter(str(row["choice"]) for row in rows)

    by_session_trial: dict[str, dict[str, Any]] = defaultdict(dict)
    for row in rows:
        by_session_trial[row["session_id"]][row["trial_id"]] = row[
            "preference_high"
        ]

    repeat_matches = 0
    repeat_total = 0
    attention_correct = sum(
        int(session.get("submitted_attention_correct", 0))
        for session in sessions
    )
    attention_total = sum(
        int(session.get("submitted_attention_total", 0))
        for session in sessions
    )
    per_session: dict[str, dict[str, int]] = defaultdict(
        lambda: {
            "responses": 0,
            "repeat_matches": 0,
            "repeat_total": 0,
            "attention_correct": 0,
            "attention_total": 0,
        }
    )
    for session in sessions:
        current = per_session[session["session_id"]]
        current["attention_correct"] = int(
            session.get("submitted_attention_correct", 0)
        )
        current["attention_total"] = int(
            session.get("submitted_attention_total", 0)
        )
    sessions_with_submitted_checks = {
        session["session_id"]
        for session in sessions
        if int(session.get("submitted_attention_total", 0)) > 0
    }
    for row in rows:
        current = per_session[row["session_id"]]
        current["responses"] += 1
        if row["repeat_of"]:
            original = by_session_trial[row["session_id"]].get(str(row["repeat_of"]))
            if original is not None and row["preference_high"] is not None:
                repeat_total += 1
                current["repeat_total"] += 1
                if original == row["preference_high"]:
                    repeat_matches += 1
                    current["repeat_matches"] += 1
        if (
            row["attention_check"]
            and row["expected_choice"] is not None
            and row["session_id"] not in sessions_with_submitted_checks
        ):
            attention_total += 1
            current["attention_total"] += 1
            if row["choice"] == row["expected_choice"]:
                attention_correct += 1
                current["attention_correct"] += 1

    return {
        "descriptive_only": True,
        "session_count": len(sessions),
        "response_count": len(rows),
        "choice_counts": dict(sorted(choices.items())),
        "response_time_ms": {
            "count": len(response_times),
            "median": statistics.median(response_times) if response_times else None,
            "minimum": min(response_times) if response_times else None,
            "maximum": max(response_times) if response_times else None,
        },
        "repeat_consistency": {
            "matches": repeat_matches,
            "total": repeat_total,
            "rate": repeat_matches / repeat_total if repeat_total else None,
        },
        "attention_checks": {
            "correct": attention_correct,
            "total": attention_total,
            "rate": attention_correct / attention_total if attention_total else None,
        },
        "sessions": [
            {
                **session,
                **per_session.get(
                    session["session_id"],
                    {
                        "responses": 0,
                        "repeat_matches": 0,
                        "repeat_total": 0,
                        "attention_correct": 0,
                        "attention_total": 0,
                    },
                ),
            }
            for session in sessions
        ],
    }


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    fieldnames = list(rows[0]) if rows else [
        "session_id",
        "sequence",
        "trial_id",
        "choice",
        "response_ms",
    ]
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        protected = {
            key: (
                "'" + value
                if isinstance(value, str)
                and value.lstrip().startswith(("=", "+", "-", "@"))
                else value
            )
            for key, value in row.items()
        }
        writer.writerow(protected)
    atomic_private_text_write(path, buffer.getvalue())


def atomic_private_text_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(
        dir=path.parent,
        prefix=f".{path.name}.",
        suffix=".tmp",
        text=True,
    )
    try:
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary_name, path)
    except BaseException:
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--responses", type=Path, default=Path("data/responses"))
    parser.add_argument("--trials", type=Path, default=Path("data/trials.json"))
    parser.add_argument("--csv", type=Path, default=Path("results/responses.csv"))
    parser.add_argument(
        "--summary",
        type=Path,
        default=Path("results/response_quality.json"),
    )
    parser.add_argument(
        "--run-manifest",
        type=Path,
        default=Path("results/analysis_run_manifest.json"),
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    metadata = load_trial_metadata(args.trials)
    manifest_sha256 = hashlib.sha256(args.trials.read_bytes()).hexdigest()
    sessions, rows = normalize_sessions(
        args.responses,
        metadata,
        expected_manifest_sha256=manifest_sha256,
    )
    report = summarize(sessions, rows)
    response_files = list(iter_session_files(args.responses))
    report["provenance"] = {
        "manifest_sha256": manifest_sha256,
        "raw_response_files": [
            {"filename": path.name, "sha256": sha256_file(path)}
            for path in response_files
        ],
        "source_tree_sha256": source_tree_sha256(),
        "software": {
            "python": platform.python_version(),
            "schema_version": "1.0",
        },
        "analysis_config": {
            "descriptive_only": True,
            "random_seeds": [],
            "duplicate_session_rule": "keep lexicographically first file",
        },
        "exclusion_log": [],
    }
    write_csv(args.csv, rows)
    report["provenance"]["normalized_csv_sha256"] = sha256_file(args.csv)
    atomic_private_text_write(
        args.summary,
        json.dumps(report, indent=2, sort_keys=True) + "\n",
    )
    run_manifest = {
        "schema_version": "1.0",
        "created_at": datetime.now(UTC).isoformat(),
        "analysis": "judgment-geometry-descriptive-pilot",
        "inputs": {
            "trial_manifest": {
                "filename": args.trials.name,
                "sha256": manifest_sha256,
            },
            "response_files": report["provenance"]["raw_response_files"],
        },
        "source_tree_sha256": report["provenance"]["source_tree_sha256"],
        "software": report["provenance"]["software"],
        "outputs": {
            "normalized_csv": {
                "filename": args.csv.name,
                "sha256": sha256_file(args.csv),
            },
            "quality_summary": {
                "filename": args.summary.name,
                "sha256": sha256_file(args.summary),
            },
        },
    }
    atomic_private_text_write(
        args.run_manifest,
        json.dumps(run_manifest, indent=2, sort_keys=True) + "\n",
    )
    print(
        f"Normalized {report['response_count']} responses "
        f"from {report['session_count']} sessions."
    )
    print(f"CSV: {args.csv}")
    print(f"Quality report: {args.summary}")
    print(f"Run manifest: {args.run_manifest}")


if __name__ == "__main__":
    main()
