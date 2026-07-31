"""Synthetic evaluators for exercising the benchmark end to end.

The simulator is not a theory of real taste.  It creates known heterogeneous
preference functions, context susceptibility, observation noise, and
test-retest variation so benchmark code can be validated before human data
exists.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import math
import random
from typing import Any, Iterable, Mapping, Sequence

from .interventions import DEFAULT_CRITERIA
from .schemas import (
    CONTEXT_PARAMETERS,
    LAYOUT_PARAMETERS,
    ContextSpec,
    LayoutSpec,
    Observation,
    PairwiseTrial,
)


def _clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return min(high, max(low, value))


def _sigmoid(value: float) -> float:
    if value >= 0.0:
        denominator = 1.0 + math.exp(-min(value, 700.0))
        return 1.0 / denominator
    exponential = math.exp(max(value, -700.0))
    return exponential / (1.0 + exponential)


def _stable_seed(*parts: object) -> int:
    payload = "\x1e".join(str(part) for part in parts).encode("utf-8")
    return int.from_bytes(hashlib.blake2b(payload, digest_size=8).digest(), "big")


@dataclass(frozen=True, slots=True)
class EvaluatorProfile:
    """Parameters of one synthetic evaluator."""

    evaluator_id: str
    cohort: str
    expertise: float
    temperature: float
    lapse_rate: float
    notice_threshold: float
    criterion_ideals: Mapping[str, Mapping[str, float]]
    criterion_layout_weights: Mapping[str, Mapping[str, float]]
    criterion_context_weights: Mapping[str, Mapping[str, float]]
    criterion_interaction_weights: Mapping[str, float]

    def __post_init__(self) -> None:
        if not self.evaluator_id.strip():
            raise ValueError("evaluator_id cannot be empty")
        if self.cohort not in {"expert", "novice"}:
            raise ValueError("cohort must be expert or novice")
        if not 0.0 <= self.expertise <= 1.0:
            raise ValueError("expertise must be in [0, 1]")
        if self.temperature <= 0.0:
            raise ValueError("temperature must be positive")
        if not 0.0 <= self.lapse_rate < 1.0:
            raise ValueError("lapse_rate must be in [0, 1)")
        if not 0.0 < self.notice_threshold < 1.0:
            raise ValueError("notice_threshold must be in (0, 1)")
        criteria = set(self.criterion_ideals)
        if criteria != set(self.criterion_layout_weights):
            raise ValueError("ideal and layout-weight criteria must match")
        if criteria != set(self.criterion_context_weights):
            raise ValueError("layout and context-weight criteria must match")
        if criteria != set(self.criterion_interaction_weights):
            raise ValueError("interaction-weight criteria must match")
        for criterion in criteria:
            if set(self.criterion_ideals[criterion]) != set(LAYOUT_PARAMETERS):
                raise ValueError(f"{criterion} ideals must cover all layout parameters")
            if set(self.criterion_layout_weights[criterion]) != set(
                LAYOUT_PARAMETERS
            ):
                raise ValueError(
                    f"{criterion} layout weights must cover all layout parameters"
                )
            if set(self.criterion_context_weights[criterion]) != set(
                CONTEXT_PARAMETERS
            ):
                raise ValueError(
                    f"{criterion} context weights must cover all context parameters"
                )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


_BASE_IDEALS: dict[str, dict[str, float]] = {
    "beautiful": {
        "margin": 0.58,
        "alignment": 0.48,
        "type_scale": 0.62,
        "whitespace": 0.65,
        "density": 0.38,
        "hierarchy": 0.72,
        "image_text_ratio": 0.58,
        "contrast": 0.65,
    },
    "luxurious": {
        "margin": 0.68,
        "alignment": 0.50,
        "type_scale": 0.57,
        "whitespace": 0.77,
        "density": 0.25,
        "hierarchy": 0.76,
        "image_text_ratio": 0.63,
        "contrast": 0.70,
    },
    "timeless": {
        "margin": 0.60,
        "alignment": 0.50,
        "type_scale": 0.52,
        "whitespace": 0.66,
        "density": 0.35,
        "hierarchy": 0.68,
        "image_text_ratio": 0.52,
        "contrast": 0.58,
    },
}

_BASE_LAYOUT_WEIGHTS: dict[str, dict[str, float]] = {
    criterion: {
        "margin": 0.65,
        "alignment": 0.45,
        "type_scale": 0.70,
        "whitespace": 1.05,
        "density": 0.90,
        "hierarchy": 1.15,
        "image_text_ratio": 0.72,
        "contrast": 0.68,
    }
    for criterion in DEFAULT_CRITERIA
}

_BASE_CONTEXT_WEIGHTS: dict[str, dict[str, float]] = {
    "beautiful": {
        "masthead_prestige": 0.08,
        "provenance_prestige": 0.06,
        "price_signal": 0.03,
        "presentation_polish": 0.15,
    },
    "luxurious": {
        "masthead_prestige": 0.42,
        "provenance_prestige": 0.38,
        "price_signal": 0.31,
        "presentation_polish": 0.48,
    },
    "timeless": {
        "masthead_prestige": 0.02,
        "provenance_prestige": 0.03,
        "price_signal": -0.04,
        "presentation_polish": 0.07,
    },
}


def generate_evaluator_profiles(
    count: int,
    *,
    seed: int = 0,
    expert_fraction: float = 0.35,
    criteria: Iterable[str] = DEFAULT_CRITERIA,
) -> list[EvaluatorProfile]:
    """Create reproducible expert and novice profiles."""

    if count <= 0:
        raise ValueError("count must be positive")
    if not 0.0 <= expert_fraction <= 1.0:
        raise ValueError("expert_fraction must be in [0, 1]")
    criterion_values = tuple(criteria)
    unknown = set(criterion_values) - set(_BASE_IDEALS)
    if unknown:
        raise ValueError(f"no simulator parameters for criteria: {sorted(unknown)}")

    rng = random.Random(seed)
    flags = [True] * round(count * expert_fraction)
    flags += [False] * (count - len(flags))
    rng.shuffle(flags)
    profiles: list[EvaluatorProfile] = []
    for index, expert in enumerate(flags):
        evaluator_rng = random.Random(_stable_seed(seed, "evaluator", index))
        expertise = (
            evaluator_rng.uniform(0.72, 0.95)
            if expert
            else evaluator_rng.uniform(0.12, 0.48)
        )
        cohort = "expert" if expert else "novice"
        ideal_jitter = 0.055 if expert else 0.105
        criterion_ideals: dict[str, dict[str, float]] = {}
        criterion_layout_weights: dict[str, dict[str, float]] = {}
        criterion_context_weights: dict[str, dict[str, float]] = {}
        interactions: dict[str, float] = {}
        for criterion in criterion_values:
            criterion_ideals[criterion] = {
                variable: _clamp(
                    base + evaluator_rng.gauss(0.0, ideal_jitter), 0.12, 0.88
                )
                for variable, base in _BASE_IDEALS[criterion].items()
            }
            sensitivity_factor = 0.85 + 0.45 * expertise
            criterion_layout_weights[criterion] = {
                variable: max(
                    0.08,
                    base
                    * sensitivity_factor
                    * evaluator_rng.uniform(0.78, 1.22),
                )
                for variable, base in _BASE_LAYOUT_WEIGHTS[criterion].items()
            }
            context_factor = 1.25 - 0.45 * expertise
            criterion_context_weights[criterion] = {
                variable: base
                * context_factor
                * evaluator_rng.uniform(0.75, 1.25)
                for variable, base in _BASE_CONTEXT_WEIGHTS[criterion].items()
            }
            interactions[criterion] = (
                -0.34
                * (0.7 + expertise * 0.6)
                * evaluator_rng.uniform(0.75, 1.25)
            )
        profiles.append(
            EvaluatorProfile(
                evaluator_id=f"evaluator:{index:03d}",
                cohort=cohort,
                expertise=expertise,
                temperature=0.055 + 0.055 * (1.0 - expertise),
                lapse_rate=0.025 + 0.09 * (1.0 - expertise),
                notice_threshold=0.07 + 0.035 * (1.0 - expertise),
                criterion_ideals=criterion_ideals,
                criterion_layout_weights=criterion_layout_weights,
                criterion_context_weights=criterion_context_weights,
                criterion_interaction_weights=interactions,
            )
        )
    return profiles


def utility(
    profile: EvaluatorProfile,
    layout: LayoutSpec,
    context: ContextSpec,
    criterion: str,
) -> float:
    """Evaluate the profile's latent utility for one presented artifact."""

    if criterion not in profile.criterion_ideals:
        raise KeyError(f"profile has no parameters for criterion: {criterion}")
    ideals = profile.criterion_ideals[criterion]
    layout_weights = profile.criterion_layout_weights[criterion]
    score = 0.0
    for variable in LAYOUT_PARAMETERS:
        distance = layout.parameter(variable) - ideals[variable]
        score -= layout_weights[variable] * distance * distance
    for variable in CONTEXT_PARAMETERS:
        score += (
            profile.criterion_context_weights[criterion][variable]
            * (context.parameter(variable) - 0.5)
        )
    score += profile.criterion_interaction_weights[criterion] * (
        (layout.whitespace - 0.5) * (layout.density - 0.5)
    )
    # Presentation context changes the slope of formal judgments instead of
    # acting only as an additive halo (which would cancel in a matched pair).
    # This is a synthetic mechanism for testing context-conditioned response
    # geometry, not an empirical claim about people.
    layout_signal = sum(
        layout_weights[variable] * (layout.parameter(variable) - 0.5)
        for variable in LAYOUT_PARAMETERS
    ) / sum(layout_weights.values())
    context_signal = sum(
        context.parameter(variable) - 0.5 for variable in CONTEXT_PARAMETERS
    ) / len(CONTEXT_PARAMETERS)
    score += (
        4.0
        * profile.criterion_interaction_weights[criterion]
        * layout_signal
        * context_signal
    )
    return score


def probability_left(profile: EvaluatorProfile, trial: PairwiseTrial) -> float:
    left = utility(
        profile, trial.left_layout, trial.left_context, trial.criterion
    )
    right = utility(
        profile, trial.right_layout, trial.right_context, trial.criterion
    )
    clean = _sigmoid((left - right) / profile.temperature)
    return profile.lapse_rate * 0.5 + (1.0 - profile.lapse_rate) * clean


def simulate_observation(
    profile: EvaluatorProfile,
    trial: PairwiseTrial,
    *,
    seed: int = 0,
) -> Observation:
    """Sample one reproducible response for ``trial``."""

    if profile.evaluator_id != trial.evaluator_id:
        raise ValueError("profile and trial evaluator IDs do not match")
    probability = probability_left(profile, trial)
    rng = random.Random(_stable_seed(seed, trial.seed, trial.trial_id))
    choice_left = rng.random() < probability

    span = trial.intervention.high_value - trial.intervention.low_value
    family_factor = {
        "structural": 1.00,
        "surface": 1.08,
        "context": 0.92,
    }[trial.intervention.family]
    notice_logit = (
        span * family_factor - profile.notice_threshold
    ) / 0.028
    notice_probability = _sigmoid(notice_logit)
    noticed = rng.random() < notice_probability

    certainty = abs(probability - 0.5) * 2.0
    confidence = _clamp(
        0.42
        + 0.50 * certainty
        + 0.07 * profile.expertise
        + rng.gauss(0.0, 0.045)
    )
    response_ms = max(
        250,
        round(
            900
            + 1650 * (1.0 - confidence)
            + 350 * (1.0 - profile.expertise)
            + rng.gauss(0.0, 140)
        ),
    )
    return Observation(
        trial=trial,
        choice_left=choice_left,
        noticed=noticed,
        confidence=confidence,
        response_ms=response_ms,
        choice_probability=probability,
    )


def simulate_observations(
    profiles: Sequence[EvaluatorProfile],
    trials: Iterable[PairwiseTrial],
    *,
    seed: int = 0,
) -> list[Observation]:
    profile_by_id = {profile.evaluator_id: profile for profile in profiles}
    observations: list[Observation] = []
    for trial in trials:
        try:
            profile = profile_by_id[trial.evaluator_id]
        except KeyError as error:
            raise KeyError(
                f"no profile for trial evaluator {trial.evaluator_id!r}"
            ) from error
        observations.append(simulate_observation(profile, trial, seed=seed))
    return observations
