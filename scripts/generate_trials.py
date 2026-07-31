#!/usr/bin/env python3
"""Generate deterministic, response-free pairwise study trials."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import replace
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
from judgment_geometry.io import write_json, write_trials  # noqa: E402
from judgment_geometry.layouts import (  # noqa: E402
    default_contexts,
    generate_layout_specs,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate controlled judgment-geometry trial records."
    )
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--balance-report", type=Path)
    parser.add_argument(
        "--require-complete-cell-coverage",
        "--require-complete-design",
        dest="require_complete_cell_coverage",
        action="store_true",
        help=(
            "fail unless every assignment arm covers every "
            "criterion×context×intervention cell with complete mirrored repeats"
        ),
    )
    parser.add_argument("--layouts", type=int, default=24)
    parser.add_argument(
        "--assignment-arms",
        "--evaluators",
        dest="assignment_arms",
        type=int,
        default=12,
        help="number of independently randomized human-study assignment arms",
    )
    parser.add_argument(
        "--trials",
        type=int,
        help="exact total record count (overrides the per-evaluator limit)",
    )
    parser.add_argument(
        "--comparisons-per-arm",
        "--comparisons-per-evaluator",
        dest="comparisons_per_arm",
        type=int,
        default=144,
    )
    parser.add_argument("--repetitions", type=int, default=2)
    parser.add_argument("--magnitude", type=float, default=0.12)
    parser.add_argument("--seed", type=int, default=20260731)
    return parser


def build_balance_report(trials, *, expected_repetitions: int = 2) -> dict:
    criteria = Counter(trial.criterion for trial in trials)
    contexts = Counter(trial.left_context.publication for trial in trials)
    variables = Counter(trial.intervention.variable for trial in trials)
    cells = Counter(
        (
            trial.criterion,
            trial.left_context.publication,
            trial.intervention.variable,
        )
        for trial in trials
    )
    side_cells: dict[tuple[str, str, str], Counter] = defaultdict(Counter)
    logical_groups: dict[str, list] = defaultdict(list)
    cells_by_arm: dict[str, set[tuple[str, str, str]]] = defaultdict(set)
    anchors_by_cell: dict[tuple[str, str, str], set[str]] = defaultdict(set)
    for trial in trials:
        assignment_arm = trial.assignment_arm or trial.evaluator_id
        cell = (
            trial.criterion,
            trial.left_context.publication,
            trial.intervention.variable,
        )
        cells_by_arm[assignment_arm].add(cell)
        anchors_by_cell[cell].add(trial.anchor_id)
        key = (
            trial.intervention.family,
            trial.criterion,
            trial.left_context.publication,
        )
        side_cells[key][str(trial.intervention.positive_on_left)] += 1
        logical_key = (
            f"{assignment_arm}|"
            f"{trial.logical_comparison_key(include_evaluator=False)}"
        )
        logical_groups[logical_key].append(trial)

    mirror_violations = 0
    repeat_group_size_violations = 0
    for group in logical_groups.values():
        ordered = sorted(group, key=lambda trial: trial.repetition)
        if len(ordered) != expected_repetitions:
            repeat_group_size_violations += 1
        for left, right in zip(ordered, ordered[1:]):
            if left.intervention.positive_on_left == right.intervention.positive_on_left:
                mirror_violations += 1

    expected_cells = {
        (criterion, context, variable)
        for criterion in DEFAULT_CRITERIA
        for context in ("neutral", "editorial", "luxury")
        for variable in (
            "margin",
            "alignment",
            "type_scale",
            "whitespace",
            "density",
            "hierarchy",
            "image_text_ratio",
            "contrast",
            "masthead_prestige",
            "provenance_prestige",
            "price_signal",
            "presentation_polish",
        )
    }
    observed_cells = set(cells)
    missing = sorted(expected_cells - observed_cells)
    missing_by_evaluator = {
        evaluator_id: sorted(expected_cells - evaluator_cells)
        for evaluator_id, evaluator_cells in sorted(cells_by_arm.items())
    }
    incomplete_evaluators = {
        evaluator_id: [
            {"criterion": criterion, "context": context, "variable": variable}
            for criterion, context, variable in missing_cells
        ]
        for evaluator_id, missing_cells in missing_by_evaluator.items()
        if missing_cells
    }
    anchor_replication = {
        "|".join(cell): len(anchors_by_cell[cell])
        for cell in sorted(expected_cells)
    }
    minimum_anchor_replication = min(anchor_replication.values(), default=0)
    complete_cell_coverage = (
        bool(cells_by_arm)
        and not incomplete_evaluators
        and not missing
        and repeat_group_size_violations == 0
        and mirror_violations == 0
    )
    return {
        "records": len(trials),
        "logical_comparisons": len(logical_groups),
        "assignment_arms": len(cells_by_arm),
        "criteria": dict(sorted(criteria.items())),
        "contexts": dict(sorted(contexts.items())),
        "variables": dict(sorted(variables.items())),
        "criterion_context_variable_cells": len(observed_cells),
        "expected_criterion_context_variable_cells": len(expected_cells),
        "missing_cells": [
            {"criterion": criterion, "context": context, "variable": variable}
            for criterion, context, variable in missing
        ],
        "incomplete_assignment_arms": incomplete_evaluators,
        "expected_repetitions_per_logical_comparison": expected_repetitions,
        "repeat_group_size_violations": repeat_group_size_violations,
        "repeat_orientation_mirror_violations": mirror_violations,
        "distinct_anchor_count_by_cell_across_arms": anchor_replication,
        "minimum_distinct_anchors_per_cell_across_arms": minimum_anchor_replication,
        "side_balance": {
            "|".join(key): dict(sorted(counts.items()))
            for key, counts in sorted(side_cells.items())
        },
        "complete_cell_coverage": complete_cell_coverage,
        "cross_arm_anchor_replication": (
            len(cells_by_arm) >= 2 and minimum_anchor_replication >= 2
        ),
        "analysis_ready": False,
        "analysis_ready_note": (
            "Cell coverage is a software invariant, not evidence of statistical "
            "power. Freeze recruitment, exclusions, and sample size only after "
            "supervised timing and variance pilots."
        ),
    }


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.trials is not None and args.trials <= 0:
        raise SystemExit("--trials must be positive")
    layouts = generate_layout_specs(args.layouts, seed=args.seed)
    contexts = default_contexts()
    evaluator_ids = [
        f"arm:{index:03d}" for index in range(args.assignment_arms)
    ]
    comparisons_per_evaluator = args.comparisons_per_arm
    if args.trials is not None:
        comparisons_per_evaluator = math.ceil(
            args.trials / (args.assignment_arms * args.repetitions)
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
    # The compiler uses evaluator IDs internally to obtain independent,
    # deterministic arm randomization. Human identity is unknown at manifest
    # generation time, so preserve the internal value as an assignment arm and
    # explicitly mark evaluator identity as unassigned. Ingestion replaces the
    # latter with the random session pseudonym.
    trials = [
        replace(
            trial,
            assignment_arm=trial.evaluator_id,
            evaluator_id="unassigned",
        )
        for trial in trials
    ]
    if args.trials is not None:
        trials = trials[: args.trials]
    balance = build_balance_report(trials, expected_repetitions=args.repetitions)
    if (
        args.require_complete_cell_coverage
        and not balance["complete_cell_coverage"]
    ):
        raise SystemExit(
            "generated assignment bank has incomplete cell coverage "
            f"({len(balance['missing_cells'])} global cells missing, "
            f"{len(balance['incomplete_assignment_arms'])} incomplete arms, "
            f"{balance['repeat_group_size_violations']} incomplete repeat groups, "
            f"{balance['repeat_orientation_mirror_violations']} mirror violations)"
        )
    count = write_trials(args.output, trials)
    if args.balance_report is not None:
        write_json(args.balance_report, balance)
    summary = {
        "output": str(args.output.resolve()),
        "records": count,
        "layouts": len(layouts),
        "assignment_arms": len(evaluator_ids),
        "criteria": list(DEFAULT_CRITERIA),
        "contexts": [context.publication for context in contexts],
        "seed": args.seed,
        "complete_cell_coverage": balance["complete_cell_coverage"],
        "minimum_distinct_anchors_per_cell_across_arms": (
            balance["minimum_distinct_anchors_per_cell_across_arms"]
        ),
        "balance_report": (
            str(args.balance_report.resolve()) if args.balance_report else None
        ),
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
