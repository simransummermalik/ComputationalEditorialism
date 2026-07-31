"""Controlled intervention and pairwise-trial construction."""

from __future__ import annotations

import hashlib
import itertools
import random
from typing import Iterable, Sequence

from .schemas import (
    CONTEXT_PARAMETERS,
    LAYOUT_PARAMETERS,
    STRUCTURAL_PARAMETERS,
    ContextSpec,
    Intervention,
    LayoutSpec,
    PairwiseTrial,
)


DEFAULT_CRITERIA = ("beautiful", "luxurious", "timeless")
DEFAULT_MAGNITUDE = 0.12


def _stable_int(*parts: object) -> int:
    payload = "\x1f".join(str(part) for part in parts).encode("utf-8")
    return int.from_bytes(hashlib.blake2b(payload, digest_size=8).digest(), "big")


def intervention_family(variable: str) -> str:
    if variable in CONTEXT_PARAMETERS:
        return "context"
    if variable in STRUCTURAL_PARAMETERS:
        return "structural"
    if variable in LAYOUT_PARAMETERS:
        return "surface"
    raise KeyError(f"unknown intervention variable: {variable}")


def symmetric_values(anchor_value: float, magnitude: float) -> tuple[float, float]:
    """Return a valid low/high pair centered on ``anchor_value``.

    Near a boundary the requested magnitude is reduced on both sides rather
    than clipping only one side, preserving the symmetric intervention.
    """

    if not 0.0 <= anchor_value <= 1.0:
        raise ValueError("anchor_value must be in [0, 1]")
    if not 0.0 < magnitude <= 0.5:
        raise ValueError("magnitude must be in (0, 0.5]")
    effective = min(magnitude, anchor_value, 1.0 - anchor_value)
    if effective <= 1e-9:
        raise ValueError("cannot create a symmetric intervention at the boundary")
    return anchor_value - effective, anchor_value + effective


def make_trial(
    *,
    layout: LayoutSpec,
    context: ContextSpec,
    evaluator_id: str,
    criterion: str,
    variable: str,
    magnitude: float = DEFAULT_MAGNITUDE,
    positive_on_left: bool,
    repetition: int = 0,
    session: int = 0,
    seed: int = 0,
) -> PairwiseTrial:
    """Construct one pair that differs in exactly one named parameter."""

    if variable in LAYOUT_PARAMETERS:
        anchor_value = layout.parameter(variable)
    elif variable in CONTEXT_PARAMETERS:
        anchor_value = context.parameter(variable)
    else:
        raise KeyError(f"unknown intervention variable: {variable}")
    low_value, high_value = symmetric_values(anchor_value, magnitude)
    comparison_payload = (
        layout.layout_id,
        context.context_id,
        evaluator_id,
        criterion,
        variable,
        f"{low_value:.6f}",
        f"{high_value:.6f}",
    )
    intervention_id = f"iv:{_stable_int(*comparison_payload):016x}"
    intervention = Intervention(
        intervention_id=intervention_id,
        family=intervention_family(variable),
        variable=variable,
        magnitude=(high_value - low_value) / 2.0,
        anchor_value=anchor_value,
        low_value=low_value,
        high_value=high_value,
        positive_on_left=positive_on_left,
    )

    low_id = f"{layout.layout_id}@{variable}=low"
    high_id = f"{layout.layout_id}@{variable}=high"
    low_context_id = f"{context.context_id}@{variable}=low"
    high_context_id = f"{context.context_id}@{variable}=high"
    if variable in LAYOUT_PARAMETERS:
        low_layout = layout.with_parameter(variable, low_value, variant_id=low_id)
        high_layout = layout.with_parameter(variable, high_value, variant_id=high_id)
        low_context = high_context = context
    else:
        low_layout = high_layout = layout
        low_context = context.with_parameter(
            variable, low_value, variant_id=low_context_id
        )
        high_context = context.with_parameter(
            variable, high_value, variant_id=high_context_id
        )

    if positive_on_left:
        left_layout, right_layout = high_layout, low_layout
        left_context, right_context = high_context, low_context
    else:
        left_layout, right_layout = low_layout, high_layout
        left_context, right_context = low_context, high_context

    trial_payload = comparison_payload + (repetition, session, positive_on_left, seed)
    return PairwiseTrial(
        trial_id=f"trial:{_stable_int(*trial_payload):016x}",
        anchor_id=layout.layout_id,
        left_layout=left_layout,
        right_layout=right_layout,
        left_context=left_context,
        right_context=right_context,
        intervention=intervention,
        evaluator_id=evaluator_id,
        criterion=criterion,
        session=session,
        repetition=repetition,
        seed=seed,
    )


def generate_pairwise_trials(
    layouts: Sequence[LayoutSpec],
    *,
    evaluator_ids: Iterable[str],
    contexts: Sequence[ContextSpec],
    criteria: Iterable[str] = DEFAULT_CRITERIA,
    variables: Iterable[str] = LAYOUT_PARAMETERS + CONTEXT_PARAMETERS,
    magnitude: float = DEFAULT_MAGNITUDE,
    repetitions: int = 1,
    comparisons_per_evaluator: int | None = None,
    seed: int = 0,
) -> list[PairwiseTrial]:
    """Generate balanced randomized trials for each evaluator.

    ``comparisons_per_evaluator`` limits unique logical comparisons before
    repetitions. Criterion-by-context cells are cycled before reuse, each full
    block contains all intervention variables, and repeat 1 mirrors repeat 0
    left/right orientation to prevent side bias from contaminating reliability.
    """

    evaluator_values = tuple(evaluator_ids)
    criterion_values = tuple(criteria)
    variable_values = tuple(variables)
    if not layouts:
        raise ValueError("layouts cannot be empty")
    if not contexts:
        raise ValueError("contexts cannot be empty")
    if not evaluator_values or not all(value.strip() for value in evaluator_values):
        raise ValueError("evaluator_ids must contain non-empty strings")
    if not criterion_values or not all(value.strip() for value in criterion_values):
        raise ValueError("criteria must contain non-empty strings")
    if not variable_values:
        raise ValueError("variables cannot be empty")
    for variable in variable_values:
        intervention_family(variable)
    if repetitions <= 0:
        raise ValueError("repetitions must be positive")

    candidates = list(
        itertools.product(layouts, criterion_values, contexts, variable_values)
    )
    if comparisons_per_evaluator is not None:
        if comparisons_per_evaluator <= 0:
            raise ValueError("comparisons_per_evaluator must be positive")
        limit = min(comparisons_per_evaluator, len(candidates))
    else:
        limit = len(candidates)

    trials: list[PairwiseTrial] = []
    for evaluator_index, evaluator_id in enumerate(evaluator_values):
        selector = random.Random(_stable_int(seed, evaluator_id, "selection"))
        cells = list(itertools.product(criterion_values, contexts))
        selector.shuffle(cells)
        layout_queues: dict[tuple[str, str], list[LayoutSpec]] = {}
        for criterion, context in cells:
            queue = list(layouts)
            random.Random(
                _stable_int(
                    seed,
                    evaluator_id,
                    criterion,
                    context.context_id,
                    "layout-order",
                )
            ).shuffle(queue)
            layout_queues[(criterion, context.context_id)] = queue

        blocks: list[tuple[LayoutSpec, str, ContextSpec]] = []
        for round_index in range(len(layouts)):
            round_cells = list(cells)
            random.Random(
                _stable_int(seed, evaluator_id, round_index, "cell-order")
            ).shuffle(round_cells)
            for criterion, context in round_cells:
                layout = layout_queues[(criterion, context.context_id)][round_index]
                blocks.append((layout, criterion, context))

        # Select complete transformation vectors before partial ones.  This
        # makes local directional-alignment metrics identifiable instead of
        # scattering one variable over many unrelated anchors.
        coverage: list[tuple[LayoutSpec, str, ContextSpec, str]] = []
        for layout, criterion, context in blocks:
            block_variables = list(variable_values)
            selector.shuffle(block_variables)
            for variable in block_variables:
                if len(coverage) >= limit:
                    break
                coverage.append((layout, criterion, context, variable))
            if len(coverage) >= limit:
                break

        orientation_rng = random.Random(
            _stable_int(seed, evaluator_id, "orientation")
        )
        for comparison_index, (layout, criterion, context, variable) in enumerate(
            coverage
        ):
            first_positive_on_left = bool(orientation_rng.getrandbits(1))
            for repetition in range(repetitions):
                positive_on_left = (
                    first_positive_on_left
                    if repetition % 2 == 0
                    else not first_positive_on_left
                )
                trial_seed = _stable_int(
                    seed,
                    evaluator_id,
                    comparison_index,
                    repetition,
                )
                trials.append(
                    make_trial(
                        layout=layout,
                        context=context,
                        evaluator_id=evaluator_id,
                        criterion=criterion,
                        variable=variable,
                        magnitude=magnitude,
                        positive_on_left=positive_on_left,
                        repetition=repetition,
                        session=repetition,
                        seed=trial_seed,
                    )
                )
    return trials
