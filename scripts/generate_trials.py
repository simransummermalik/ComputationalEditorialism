#!/usr/bin/env python3
"""Generate deterministic, response-free pairwise study trials."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY_ROOT / "src"))

from judgment_geometry.interventions import (  # noqa: E402
    DEFAULT_CRITERIA,
    generate_pairwise_trials,
)
from judgment_geometry.io import write_trials  # noqa: E402
from judgment_geometry.layouts import (  # noqa: E402
    default_contexts,
    generate_layout_specs,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate controlled judgment-geometry trial records."
    )
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--layouts", type=int, default=24)
    parser.add_argument("--evaluators", type=int, default=12)
    parser.add_argument(
        "--trials",
        type=int,
        help="exact total record count (overrides the per-evaluator limit)",
    )
    parser.add_argument("--comparisons-per-evaluator", type=int, default=144)
    parser.add_argument("--repetitions", type=int, default=2)
    parser.add_argument("--magnitude", type=float, default=0.12)
    parser.add_argument("--seed", type=int, default=20260731)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.trials is not None and args.trials <= 0:
        raise SystemExit("--trials must be positive")
    layouts = generate_layout_specs(args.layouts, seed=args.seed)
    contexts = default_contexts()
    evaluator_ids = [f"evaluator:{index:03d}" for index in range(args.evaluators)]
    comparisons_per_evaluator = args.comparisons_per_evaluator
    if args.trials is not None:
        comparisons_per_evaluator = math.ceil(
            args.trials / (args.evaluators * args.repetitions)
        )
    trials = generate_pairwise_trials(
        layouts,
        evaluator_ids=evaluator_ids,
        contexts=contexts,
        criteria=DEFAULT_CRITERIA,
        magnitude=args.magnitude,
        repetitions=args.repetitions,
        comparisons_per_evaluator=comparisons_per_evaluator,
        seed=args.seed + 1,
    )
    if args.trials is not None:
        trials = trials[: args.trials]
    count = write_trials(args.output, trials)
    summary = {
        "output": str(args.output.resolve()),
        "records": count,
        "layouts": len(layouts),
        "evaluators": len(evaluator_ids),
        "criteria": list(DEFAULT_CRITERIA),
        "contexts": [context.publication for context in contexts],
        "seed": args.seed,
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
