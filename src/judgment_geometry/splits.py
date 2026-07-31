"""Leakage-aware train/test splits for distinct judgment shifts."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import random
from typing import Any, Callable, Iterable, Mapping, Sequence, TypeVar

from .schemas import Observation


T = TypeVar("T")


def _stable_seed(seed: int, label: str) -> int:
    payload = f"{seed}\x1f{label}".encode("utf-8")
    return int.from_bytes(hashlib.blake2b(payload, digest_size=8).digest(), "big")


def _choose_holdout(
    values: Iterable[T], *, fraction: float, seed: int, label: str
) -> frozenset[T]:
    unique = sorted(set(values), key=str)
    if len(unique) < 2:
        raise ValueError(f"{label} shift requires at least two distinct values")
    count = max(1, round(len(unique) * fraction))
    count = min(count, len(unique) - 1)
    rng = random.Random(_stable_seed(seed, label))
    rng.shuffle(unique)
    return frozenset(unique[:count])


@dataclass(frozen=True, slots=True)
class ShiftSplit:
    """Indices and held-out factors for one generalization condition."""

    name: str
    train_indices: tuple[int, ...]
    test_indices: tuple[int, ...]
    holdout: Mapping[str, tuple[str, ...]]

    def __post_init__(self) -> None:
        if not self.name:
            raise ValueError("split name cannot be empty")
        if not self.train_indices or not self.test_indices:
            raise ValueError(f"{self.name} split needs non-empty train and test sets")
        overlap = set(self.train_indices) & set(self.test_indices)
        if overlap:
            raise ValueError(f"{self.name} split has train/test overlap")

    def materialize(
        self, observations: Sequence[Observation]
    ) -> tuple[list[Observation], list[Observation]]:
        return (
            [observations[index] for index in self.train_indices],
            [observations[index] for index in self.test_indices],
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "train_size": len(self.train_indices),
            "test_size": len(self.test_indices),
            "holdout": {key: list(value) for key, value in self.holdout.items()},
        }


def _factor_split(
    observations: Sequence[Observation],
    *,
    name: str,
    extractor: Callable[[Observation], str],
    holdout_fraction: float,
    seed: int,
) -> ShiftSplit:
    held = _choose_holdout(
        (extractor(item) for item in observations),
        fraction=holdout_fraction,
        seed=seed,
        label=name,
    )
    train = tuple(
        index
        for index, item in enumerate(observations)
        if extractor(item) not in held
    )
    test = tuple(
        index
        for index, item in enumerate(observations)
        if extractor(item) in held
    )
    return ShiftSplit(
        name=name,
        train_indices=train,
        test_indices=test,
        holdout={name: tuple(sorted(map(str, held)))},
    )


def _iid_group_split(
    observations: Sequence[Observation],
    *,
    test_fraction: float,
    seed: int,
) -> ShiftSplit:
    # Keep repeated presentations of one logical comparison on the same side.
    groups: dict[str, list[int]] = {}
    for index, observation in enumerate(observations):
        key = observation.trial.logical_comparison_key(include_evaluator=True)
        groups.setdefault(key, []).append(index)
    test_groups = _choose_holdout(
        groups,
        fraction=test_fraction,
        seed=seed,
        label="iid_group",
    )
    test = tuple(
        index
        for key, indices in groups.items()
        if key in test_groups
        for index in indices
    )
    train = tuple(
        index
        for key, indices in groups.items()
        if key not in test_groups
        for index in indices
    )
    return ShiftSplit(
        name="iid",
        train_indices=train,
        test_indices=test,
        holdout={"comparison_groups": tuple(sorted(test_groups))},
    )


def make_shift_splits(
    observations: Sequence[Observation],
    *,
    holdout_fraction: float = 0.25,
    seed: int = 0,
) -> dict[str, ShiftSplit]:
    """Build splits for IID and five explicitly different shifts.

    The compound condition trains on neither held-out evaluator nor held-out
    artifact and tests only on their intersection.  Records containing exactly
    one held-out factor are deliberately unused in that condition.
    """

    if len(observations) < 4:
        raise ValueError("at least four observations are required")
    if not 0.0 < holdout_fraction < 1.0:
        raise ValueError("holdout_fraction must be in (0, 1)")

    artifact = lambda item: item.trial.anchor_id
    intervention = lambda item: item.trial.intervention.variable
    evaluator = lambda item: item.trial.evaluator_id
    context = lambda item: item.trial.left_context.publication
    criterion = lambda item: item.trial.criterion

    splits = {
        "iid": _iid_group_split(
            observations, test_fraction=holdout_fraction, seed=seed
        ),
        "artifact": _factor_split(
            observations=observations,
            name="artifact",
            extractor=artifact,
            holdout_fraction=holdout_fraction,
            seed=seed,
        ),
        "intervention": _factor_split(
            observations=observations,
            name="intervention",
            extractor=intervention,
            holdout_fraction=holdout_fraction,
            seed=seed,
        ),
        "evaluator": _factor_split(
            observations=observations,
            name="evaluator",
            extractor=evaluator,
            holdout_fraction=holdout_fraction,
            seed=seed,
        ),
        "context": _factor_split(
            observations=observations,
            name="context",
            extractor=context,
            holdout_fraction=holdout_fraction,
            seed=seed,
        ),
        "criterion": _factor_split(
            observations=observations,
            name="criterion",
            extractor=criterion,
            holdout_fraction=holdout_fraction,
            seed=seed,
        ),
    }

    held_evaluators = _choose_holdout(
        (evaluator(item) for item in observations),
        fraction=holdout_fraction,
        seed=seed,
        label="compound_evaluator",
    )
    # Sparse balanced designs need not contain every artifact for every
    # evaluator.  Select compound artifacts from those actually paired with a
    # held evaluator, which guarantees the test intersection is observable.
    compound_artifact_candidates = {
        artifact(item)
        for item in observations
        if evaluator(item) in held_evaluators
    }
    all_artifacts = set(artifact(item) for item in observations)
    if len(compound_artifact_candidates) >= 2:
        held_artifacts = _choose_holdout(
            compound_artifact_candidates,
            fraction=holdout_fraction,
            seed=seed,
            label="compound_artifact",
        )
    elif compound_artifact_candidates and len(all_artifacts) >= 2:
        held_artifacts = frozenset(compound_artifact_candidates)
    else:
        raise ValueError(
            "compound shift needs a held evaluator with at least one artifact"
        )
    compound_train = tuple(
        index
        for index, item in enumerate(observations)
        if evaluator(item) not in held_evaluators
        and artifact(item) not in held_artifacts
    )
    compound_test = tuple(
        index
        for index, item in enumerate(observations)
        if evaluator(item) in held_evaluators
        and artifact(item) in held_artifacts
    )
    splits["compound"] = ShiftSplit(
        name="compound",
        train_indices=compound_train,
        test_indices=compound_test,
        holdout={
            "evaluator": tuple(sorted(held_evaluators)),
            "artifact": tuple(sorted(held_artifacts)),
        },
    )
    return splits
