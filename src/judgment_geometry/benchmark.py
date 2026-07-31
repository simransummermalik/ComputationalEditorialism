"""End-to-end synthetic benchmark orchestration."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from .interventions import DEFAULT_CRITERIA, generate_pairwise_trials
from .layouts import default_contexts, generate_layout_specs
from .metrics import (
    directional_alignment,
    intervention_delta_metrics,
    k_shot_adaptation_metrics,
    pairwise_metrics,
    test_retest_reliability,
)
from .models import EvaluatorConditionedBradleyTerry
from .schemas import Observation, PairwiseTrial
from .simulation import (
    EvaluatorProfile,
    generate_evaluator_profiles,
    simulate_observations,
)
from .splits import ShiftSplit, make_shift_splits


@dataclass(frozen=True, slots=True)
class SyntheticBenchmarkConfig:
    layout_count: int = 30
    evaluator_count: int = 14
    comparisons_per_evaluator: int = 144
    repetitions: int = 2
    intervention_magnitude: float = 0.12
    expert_fraction: float = 0.35
    holdout_fraction: float = 0.25
    seed: int = 20260731

    def __post_init__(self) -> None:
        if self.layout_count < 4:
            raise ValueError("layout_count must be at least 4")
        if self.evaluator_count < 4:
            raise ValueError("evaluator_count must be at least 4")
        if self.comparisons_per_evaluator < 12:
            raise ValueError("comparisons_per_evaluator must be at least 12")
        if self.repetitions <= 0:
            raise ValueError("repetitions must be positive")
        if not 0.0 < self.intervention_magnitude <= 0.5:
            raise ValueError("intervention_magnitude must be in (0, 0.5]")
        if not 0.0 <= self.expert_fraction <= 1.0:
            raise ValueError("expert_fraction must be in [0, 1]")
        if not 0.0 < self.holdout_fraction < 1.0:
            raise ValueError("holdout_fraction must be in (0, 1)")


@dataclass(slots=True)
class SyntheticDataset:
    profiles: list[EvaluatorProfile]
    trials: list[PairwiseTrial]
    observations: list[Observation]


def create_synthetic_dataset(
    config: SyntheticBenchmarkConfig,
) -> SyntheticDataset:
    layouts = generate_layout_specs(config.layout_count, seed=config.seed)
    contexts = default_contexts()
    profiles = generate_evaluator_profiles(
        config.evaluator_count,
        seed=config.seed + 1,
        expert_fraction=config.expert_fraction,
    )
    trials = generate_pairwise_trials(
        layouts,
        evaluator_ids=[profile.evaluator_id for profile in profiles],
        contexts=contexts,
        criteria=DEFAULT_CRITERIA,
        magnitude=config.intervention_magnitude,
        repetitions=config.repetitions,
        comparisons_per_evaluator=config.comparisons_per_evaluator,
        seed=config.seed + 2,
    )
    observations = simulate_observations(
        profiles, trials, seed=config.seed + 3
    )
    return SyntheticDataset(
        profiles=profiles, trials=trials, observations=observations
    )


def _prediction_report(
    observations: list[Observation], probabilities: list[float]
) -> dict[str, Any]:
    return {
        "pairwise": pairwise_metrics(observations, probabilities),
        "intervention_delta": intervention_delta_metrics(
            observations, probabilities
        ),
        "directional_alignment": directional_alignment(
            observations, probabilities
        ),
    }


def _evaluate_split(
    observations: list[Observation],
    split: ShiftSplit,
    *,
    seed: int,
) -> dict[str, Any]:
    train, test = split.materialize(observations)
    conditioned = EvaluatorConditionedBradleyTerry(criteria=DEFAULT_CRITERIA)
    conditioned.fit(train)
    pooled = conditioned.pooled
    pooled_probabilities = pooled.predict(item.trial for item in test)
    conditioned_probabilities = conditioned.predict(item.trial for item in test)
    result: dict[str, Any] = {
        "specification": split.to_dict(),
        "pooled_bradley_terry": _prediction_report(
            test, pooled_probabilities
        ),
        "evaluator_conditioned_bradley_terry": _prediction_report(
            test, conditioned_probabilities
        ),
    }
    if split.name == "evaluator":
        result["k_shot_adaptation"] = k_shot_adaptation_metrics(
            pooled,
            test,
            k_values=(0, 1, 4, 16),
            seed=seed,
        )
    return result


def run_synthetic_benchmark(
    config: SyntheticBenchmarkConfig,
) -> tuple[SyntheticDataset, dict[str, Any]]:
    dataset = create_synthetic_dataset(config)
    splits = make_shift_splits(
        dataset.observations,
        holdout_fraction=config.holdout_fraction,
        seed=config.seed + 4,
    )
    cohort_counts: dict[str, int] = {}
    for profile in dataset.profiles:
        cohort_counts[profile.cohort] = cohort_counts.get(profile.cohort, 0) + 1
    report: dict[str, Any] = {
        "benchmark": "judgment-geometry-synthetic",
        "schema_version": "1.0",
        "config": asdict(config),
        "dataset": {
            "profiles": len(dataset.profiles),
            "trials": len(dataset.trials),
            "observations": len(dataset.observations),
            "cohorts": cohort_counts,
            "criteria": list(DEFAULT_CRITERIA),
            "contexts": [
                context.publication for context in default_contexts()
            ],
        },
        "test_retest": test_retest_reliability(dataset.observations),
        "splits": {},
    }
    for name, split in splits.items():
        report["splits"][name] = _evaluate_split(
            dataset.observations, split, seed=config.seed + 5
        )
    return dataset, report
