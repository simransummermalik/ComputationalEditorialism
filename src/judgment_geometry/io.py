"""JSON and JSONL persistence for benchmark records."""

from __future__ import annotations

import json
import os
from pathlib import Path
import tempfile
from typing import Any, Iterable

from .schemas import Observation, PairwiseTrial


def _atomic_text_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=path.parent, text=True
    )
    try:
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


def write_json(path: str | Path, value: Any) -> None:
    _atomic_text_write(
        Path(path), json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n"
    )


def write_trials(path: str | Path, trials: Iterable[PairwiseTrial]) -> int:
    records = [trial.to_record() for trial in trials]
    text = "".join(
        json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False)
        + "\n"
        for record in records
    )
    _atomic_text_write(Path(path), text)
    return len(records)


def write_observations(
    path: str | Path, observations: Iterable[Observation]
) -> int:
    records = [observation.to_record() for observation in observations]
    text = "".join(
        json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False)
        + "\n"
        for record in records
    )
    _atomic_text_write(Path(path), text)
    return len(records)


def _read_jsonl(path: str | Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    with Path(path).open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                value = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"invalid JSON on line {line_number}: {error}") from error
            if not isinstance(value, dict):
                raise ValueError(f"line {line_number} is not a JSON object")
            records.append(value)
    return records


def read_trials(path: str | Path) -> list[PairwiseTrial]:
    return [PairwiseTrial.from_record(record) for record in _read_jsonl(path)]


def read_observations(path: str | Path) -> list[Observation]:
    return [Observation.from_record(record) for record in _read_jsonl(path)]
