"""Installed command-line entry point for the synthetic benchmark."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .benchmark import SyntheticBenchmarkConfig, run_synthetic_benchmark
from .io import write_json, write_observations


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="judgment-geometry")
    parser.add_argument("--output", "--report", dest="report", type=Path, required=True)
    parser.add_argument("--observations", type=Path)
    parser.add_argument("--layouts", type=int, default=30)
    parser.add_argument("--evaluators", type=int, default=14)
    parser.add_argument("--comparisons-per-evaluator", type=int, default=144)
    parser.add_argument("--repetitions", type=int, default=2)
    parser.add_argument("--magnitude", type=float, default=0.12)
    parser.add_argument("--expert-fraction", type=float, default=0.35)
    parser.add_argument("--holdout-fraction", type=float, default=0.25)
    parser.add_argument("--seed", type=int, default=20260731)
    return parser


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
    write_json(args.report, report)
    if args.observations:
        write_observations(args.observations, dataset.observations)
    print(
        json.dumps(
            {
                "report": str(args.report.resolve()),
                "observations": len(dataset.observations),
                "splits": list(report["splits"]),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
