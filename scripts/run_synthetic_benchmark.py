#!/usr/bin/env python3
"""Generate synthetic responses and evaluate all shift conditions."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import platform
import sys
from datetime import UTC, datetime


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY_ROOT / "src"))

from judgment_geometry.benchmark import (  # noqa: E402
    SyntheticBenchmarkConfig,
    run_synthetic_benchmark,
)
from judgment_geometry.io import write_json, write_observations  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run the dependency-free synthetic judgment benchmark."
    )
    parser.add_argument(
        "--report", "--output", dest="report", type=Path, required=True
    )
    parser.add_argument("--observations", type=Path)
    parser.add_argument("--run-manifest", type=Path)
    parser.add_argument("--layouts", type=int, default=30)
    parser.add_argument("--evaluators", type=int, default=14)
    parser.add_argument("--comparisons-per-evaluator", type=int, default=144)
    parser.add_argument("--repetitions", type=int, default=2)
    parser.add_argument("--magnitude", type=float, default=0.12)
    parser.add_argument("--expert-fraction", type=float, default=0.35)
    parser.add_argument("--holdout-fraction", type=float, default=0.25)
    parser.add_argument("--seed", type=int, default=20260731)
    return parser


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


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    config = SyntheticBenchmarkConfig(
        layout_count=args.layouts,
        evaluator_count=args.evaluators,
        comparisons_per_evaluator=args.comparisons_per_evaluator,
        repetitions=args.repetitions,
        intervention_magnitude=args.magnitude,
        expert_fraction=args.expert_fraction,
        holdout_fraction=args.holdout_fraction,
        seed=args.seed,
    )
    dataset, report = run_synthetic_benchmark(config)
    if args.observations is not None:
        write_observations(args.observations, dataset.observations)
    report["provenance"] = {
        "deterministic": True,
        "source_tree_sha256": source_tree_sha256(),
        "software": {
            "python": platform.python_version(),
            "schema_version": "1.0",
        },
        "seed_schedule": {
            "base": config.seed,
            "profiles": config.seed + 1,
            "trial_generation": config.seed + 2,
            "response_simulation": config.seed + 3,
            "shift_splits": config.seed + 4,
            "adaptation": config.seed + 5,
        },
        "observation_file_sha256": (
            sha256_file(args.observations)
            if args.observations is not None
            else None
        ),
    }
    write_json(args.report, report)
    if args.run_manifest is not None:
        run_manifest = {
            "schema_version": "1.0",
            "created_at": datetime.now(UTC).isoformat(),
            "benchmark": report["benchmark"],
            "config": report["config"],
            "source_tree_sha256": report["provenance"]["source_tree_sha256"],
            "software": report["provenance"]["software"],
            "outputs": {
                "report": {
                    "filename": args.report.name,
                    "sha256": sha256_file(args.report),
                },
                "observations": (
                    {
                        "filename": args.observations.name,
                        "sha256": sha256_file(args.observations),
                    }
                    if args.observations is not None
                    else None
                ),
            },
        }
        write_json(args.run_manifest, run_manifest)
    summary = {
        "report": str(args.report.resolve()),
        "observations": len(dataset.observations),
        "observation_output": (
            str(args.observations.resolve()) if args.observations else None
        ),
        "run_manifest": (
            str(args.run_manifest.resolve()) if args.run_manifest else None
        ),
        "splits": {
            name: {
                "train": value["specification"]["train_size"],
                "test": value["specification"]["test_size"],
            }
            for name, value in report["splits"].items()
        },
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
