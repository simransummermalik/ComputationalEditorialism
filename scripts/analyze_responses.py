#!/usr/bin/env python3
"""Normalize pilot response files and produce a descriptive quality report."""

from __future__ import annotations

import argparse
import csv
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def first(value: dict[str, Any], *names: str, default: Any = None) -> Any:
    for name in names:
        if name in value:
            return value[name]
    return default


def load_trial_metadata(path: Path | None) -> dict[str, dict[str, Any]]:
    if path is None or not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    try:
        raw = json.loads(text)
        if isinstance(raw, dict):
            trials = raw.get("trials", [raw])
        else:
            trials = raw
    except json.JSONDecodeError:
        trials = [
            json.loads(line)
            for line in text.splitlines()
            if line.strip()
        ]
    if not isinstance(trials, list):
        raise ValueError("trial manifest must be an array or contain a trials array")

    output: dict[str, dict[str, Any]] = {}
    for record in trials:
        if not isinstance(record, dict):
            continue
        trial = record.get("trial", record)
        if not isinstance(trial, dict):
            continue
        trial_id = first(trial, "trial_id", "trialId", "id")
        if trial_id is not None:
            value = dict(trial)
            value["_logical_key"] = logical_trial_key(value)
            output[str(trial_id)] = value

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
        trial.get("evaluator_id", ""),
        trial.get("anchor_id", ""),
        context.get("publication", "") if isinstance(context, dict) else "",
        trial.get("criterion", ""),
        intervention.get("variable", "") if isinstance(intervention, dict) else "",
        intervention.get("low_value", "") if isinstance(intervention, dict) else "",
        intervention.get("high_value", "") if isinstance(intervention, dict) else "",
    )
    return "|".join(str(value) for value in values)


def iter_session_files(directory: Path) -> Iterable[Path]:
    if not directory.exists():
        return []
    return sorted(path for path in directory.glob("*.json") if path.is_file())


def normalize_sessions(
    response_dir: Path,
    trial_metadata: dict[str, dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    sessions: list[dict[str, Any]] = []
    rows: list[dict[str, Any]] = []
    seen_sessions: set[str] = set()

    for path in iter_session_files(response_dir):
        payload = read_json(path)
        if not isinstance(payload, dict):
            raise ValueError(f"{path}: root must be an object")
        session_id = str(first(payload, "session_id", "sessionId", default=""))
        if not session_id:
            raise ValueError(f"{path}: missing session_id")
        if session_id in seen_sessions:
            raise ValueError(f"duplicate session_id: {session_id}")
        seen_sessions.add(session_id)

        responses = payload.get("responses", [])
        if not isinstance(responses, list):
            raise ValueError(f"{path}: responses must be an array")
        sessions.append(
            {
                "session_id": session_id,
                "response_count": len(responses),
                "received_at": payload.get("received_at"),
                "source_file": path.name,
            }
        )

        for sequence, response in enumerate(responses):
            if not isinstance(response, dict):
                raise ValueError(f"{path}: response {sequence} must be an object")
            trial_id = str(first(response, "trial_id", "trialId", "id", default=""))
            metadata = trial_metadata.get(trial_id, {})
            if trial_metadata and not metadata:
                raise ValueError(f"{path}: unknown trial_id {trial_id!r}")
            raw_rt = first(
                response,
                "response_ms",
                "responseMs",
                "reaction_time_ms",
                "reactionTime",
            )
            try:
                response_ms = float(raw_rt) if raw_rt is not None else None
            except (TypeError, ValueError):
                response_ms = None
            intervention = metadata.get("intervention", {})
            context = metadata.get("left_context", {})
            positive_on_left = (
                intervention.get("positive_on_left")
                if isinstance(intervention, dict)
                else None
            )
            choice = response.get("choice")
            preference_high = None
            if choice in {"left", "right"} and isinstance(positive_on_left, bool):
                preference_high = (
                    choice == "left" if positive_on_left else choice == "right"
                )
            rows.append(
                {
                    "session_id": session_id,
                    "sequence": sequence,
                    "trial_id": trial_id,
                    "choice": choice,
                    "preference_high": preference_high,
                    "positive_on_left": positive_on_left,
                    "response_ms": response_ms,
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
    attention_correct = 0
    attention_total = 0
    per_session: dict[str, dict[str, int]] = defaultdict(
        lambda: {
            "responses": 0,
            "repeat_matches": 0,
            "repeat_total": 0,
            "attention_correct": 0,
            "attention_total": 0,
        }
    )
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
        if row["attention_check"] and row["expected_choice"] is not None:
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
            {"session_id": session_id, **values}
            for session_id, values in sorted(per_session.items())
        ],
    }


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0]) if rows else [
        "session_id",
        "sequence",
        "trial_id",
        "choice",
        "response_ms",
    ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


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
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    metadata = load_trial_metadata(args.trials)
    sessions, rows = normalize_sessions(args.responses, metadata)
    report = summarize(sessions, rows)
    write_csv(args.csv, rows)
    args.summary.parent.mkdir(parents=True, exist_ok=True)
    args.summary.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(
        f"Normalized {report['response_count']} responses "
        f"from {report['session_count']} sessions."
    )
    print(f"CSV: {args.csv}")
    print(f"Quality report: {args.summary}")


if __name__ == "__main__":
    main()
