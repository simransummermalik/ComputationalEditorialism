"""Small dependency-free Bradley--Terry regression baselines."""

from __future__ import annotations

import math
from typing import Iterable, Mapping, Sequence

from .interventions import DEFAULT_CRITERIA
from .schemas import (
    CONTEXT_PARAMETERS,
    LAYOUT_PARAMETERS,
    ContextSpec,
    LayoutSpec,
    Observation,
    PairwiseTrial,
)


def _sigmoid(value: float) -> float:
    if value >= 0.0:
        return 1.0 / (1.0 + math.exp(-min(value, 700.0)))
    exponential = math.exp(max(value, -700.0))
    return exponential / (1.0 + exponential)


def _dot(left: Sequence[float], right: Sequence[float]) -> float:
    return sum(a * b for a, b in zip(left, right))


class FeatureEncoder:
    """Encode artifact utility so a pair follows the Bradley--Terry form.

    The feature map contains linear and quadratic layout terms, linear context
    terms, layout-by-context products, and one whitespace-density interaction.
    A shared block supports unseen criteria; criterion-specific blocks support
    different definitions of "beautiful", "luxurious", and "timeless".
    """

    def __init__(self, criteria: Iterable[str] = DEFAULT_CRITERIA) -> None:
        values = tuple(dict.fromkeys(criteria))
        if not values or not all(value.strip() for value in values):
            raise ValueError("criteria must contain non-empty strings")
        self.criteria = values
        base_names = [f"layout:{name}" for name in LAYOUT_PARAMETERS]
        base_names += [f"layout_squared:{name}" for name in LAYOUT_PARAMETERS]
        base_names += [f"context:{name}" for name in CONTEXT_PARAMETERS]
        base_names += [
            f"layout_context:{layout_name}*{context_name}"
            for layout_name in LAYOUT_PARAMETERS
            for context_name in CONTEXT_PARAMETERS
        ]
        base_names += ["interaction:whitespace_density"]
        self.base_feature_names = tuple(base_names)
        names = [f"shared/{name}" for name in self.base_feature_names]
        for criterion in self.criteria:
            names.extend(
                f"criterion={criterion}/{name}" for name in self.base_feature_names
            )
        self.feature_names = tuple(names)

    @property
    def dimension(self) -> int:
        return len(self.feature_names)

    def _base_features(
        self, layout: LayoutSpec, context: ContextSpec
    ) -> tuple[float, ...]:
        layout_values = tuple(2.0 * value - 1.0 for value in layout.feature_values())
        context_values = tuple(
            2.0 * value - 1.0 for value in context.feature_values()
        )
        squared = tuple(value * value for value in layout_values)
        layout_context = tuple(
            layout_value * context_value
            for layout_value in layout_values
            for context_value in context_values
        )
        interaction = (
            (2.0 * layout.whitespace - 1.0)
            * (2.0 * layout.density - 1.0),
        )
        return (
            layout_values
            + squared
            + context_values
            + layout_context
            + interaction
        )

    def encode_side(
        self,
        layout: LayoutSpec,
        context: ContextSpec,
        criterion: str,
    ) -> tuple[float, ...]:
        base = self._base_features(layout, context)
        blocks: list[float] = list(base)
        zeros = (0.0,) * len(base)
        for known_criterion in self.criteria:
            blocks.extend(base if criterion == known_criterion else zeros)
        return tuple(blocks)

    def difference(self, trial: PairwiseTrial) -> tuple[float, ...]:
        left = self.encode_side(
            trial.left_layout, trial.left_context, trial.criterion
        )
        right = self.encode_side(
            trial.right_layout, trial.right_context, trial.criterion
        )
        return tuple(a - b for a, b in zip(left, right))


def _fit_logistic_weights(
    observations: Sequence[Observation],
    *,
    encoder: FeatureEncoder,
    prior: Sequence[float] | None,
    l2: float,
    epochs: int,
    learning_rate: float,
) -> tuple[float, ...]:
    if not observations:
        raise ValueError("cannot fit a model without observations")
    if l2 < 0.0:
        raise ValueError("l2 must be non-negative")
    if epochs <= 0 or learning_rate <= 0.0:
        raise ValueError("epochs and learning_rate must be positive")
    if prior is None:
        prior_values = (0.0,) * encoder.dimension
    else:
        prior_values = tuple(float(value) for value in prior)
        if len(prior_values) != encoder.dimension:
            raise ValueError("prior has the wrong feature dimension")
    weights = list(prior_values)
    examples = []
    for item in observations:
        dense = encoder.difference(item.trial)
        sparse = tuple(
            (index, value) for index, value in enumerate(dense) if value
        )
        examples.append((sparse, 1.0 if item.choice_left else 0.0))
    inverse_count = 1.0 / len(examples)
    previous_loss = math.inf
    quiet_epochs = 0
    for epoch in range(epochs):
        gradient = [0.0] * encoder.dimension
        loss = 0.0
        for features, target in examples:
            probability = _sigmoid(
                sum(weights[index] * value for index, value in features)
            )
            error = probability - target
            for index, value in features:
                gradient[index] += error * value
            clipped = min(1.0 - 1e-12, max(1e-12, probability))
            loss -= target * math.log(clipped) + (1.0 - target) * math.log(
                1.0 - clipped
            )
        regularization = 0.0
        for index, (weight, center) in enumerate(zip(weights, prior_values)):
            displacement = weight - center
            gradient[index] = gradient[index] * inverse_count + l2 * displacement
            regularization += displacement * displacement
        loss = loss * inverse_count + 0.5 * l2 * regularization

        gradient_norm = math.sqrt(sum(value * value for value in gradient))
        if gradient_norm > 5.0:
            scale = 5.0 / gradient_norm
            gradient = [value * scale for value in gradient]
        step = learning_rate / math.sqrt(1.0 + epoch / 30.0)
        for index, value in enumerate(gradient):
            weights[index] -= step * value

        if abs(previous_loss - loss) < 1e-9:
            quiet_epochs += 1
            if quiet_epochs >= 8:
                break
        else:
            quiet_epochs = 0
        previous_loss = loss
    return tuple(weights)


class PooledBradleyTerry:
    """A pooled parametric Bradley--Terry utility model."""

    def __init__(
        self,
        *,
        criteria: Iterable[str] = DEFAULT_CRITERIA,
        l2: float = 0.025,
        epochs: int = 320,
        learning_rate: float = 0.45,
    ) -> None:
        self.encoder = FeatureEncoder(criteria)
        self.l2 = l2
        self.epochs = epochs
        self.learning_rate = learning_rate
        self.weights: tuple[float, ...] | None = None

    def fit(self, observations: Sequence[Observation]) -> "PooledBradleyTerry":
        self.weights = _fit_logistic_weights(
            observations,
            encoder=self.encoder,
            prior=None,
            l2=self.l2,
            epochs=self.epochs,
            learning_rate=self.learning_rate,
        )
        return self

    def _require_weights(self) -> tuple[float, ...]:
        if self.weights is None:
            raise RuntimeError("model must be fitted before prediction")
        return self.weights

    def predict_trial(self, trial: PairwiseTrial) -> float:
        return self.predict_trial_with_weights(trial, self._require_weights())

    def predict_trial_with_weights(
        self, trial: PairwiseTrial, weights: Sequence[float]
    ) -> float:
        return _sigmoid(_dot(weights, self.encoder.difference(trial)))

    def predict(self, trials: Iterable[PairwiseTrial]) -> list[float]:
        return [self.predict_trial(trial) for trial in trials]

    def adapt(
        self,
        support: Sequence[Observation],
        *,
        l2_to_global: float = 0.22,
        epochs: int = 180,
        learning_rate: float = 0.32,
    ) -> tuple[float, ...]:
        """Return evaluator-specific weights learned around the pooled prior."""

        prior = self._require_weights()
        if not support:
            return prior
        evaluator_ids = {item.trial.evaluator_id for item in support}
        if len(evaluator_ids) != 1:
            raise ValueError("adaptation support must belong to one evaluator")
        return _fit_logistic_weights(
            support,
            encoder=self.encoder,
            prior=prior,
            l2=l2_to_global,
            epochs=epochs,
            learning_rate=learning_rate,
        )


class EvaluatorConditionedBradleyTerry:
    """Hierarchical approximation with shrinkage toward one pooled model."""

    def __init__(
        self,
        *,
        criteria: Iterable[str] = DEFAULT_CRITERIA,
        pooled_l2: float = 0.025,
        evaluator_l2: float = 0.16,
        pooled_epochs: int = 320,
        evaluator_epochs: int = 190,
        learning_rate: float = 0.42,
        minimum_evaluator_observations: int = 4,
    ) -> None:
        self.pooled = PooledBradleyTerry(
            criteria=criteria,
            l2=pooled_l2,
            epochs=pooled_epochs,
            learning_rate=learning_rate,
        )
        self.evaluator_l2 = evaluator_l2
        self.evaluator_epochs = evaluator_epochs
        self.learning_rate = learning_rate
        self.minimum_evaluator_observations = minimum_evaluator_observations
        self.evaluator_weights: dict[str, tuple[float, ...]] = {}

    @property
    def encoder(self) -> FeatureEncoder:
        return self.pooled.encoder

    def fit(
        self, observations: Sequence[Observation]
    ) -> "EvaluatorConditionedBradleyTerry":
        self.pooled.fit(observations)
        prior = self.pooled._require_weights()
        grouped: dict[str, list[Observation]] = {}
        for observation in observations:
            grouped.setdefault(observation.trial.evaluator_id, []).append(observation)
        self.evaluator_weights = {}
        for evaluator_id, evaluator_observations in grouped.items():
            if len(evaluator_observations) < self.minimum_evaluator_observations:
                continue
            self.evaluator_weights[evaluator_id] = _fit_logistic_weights(
                evaluator_observations,
                encoder=self.encoder,
                prior=prior,
                l2=self.evaluator_l2,
                epochs=self.evaluator_epochs,
                learning_rate=self.learning_rate,
            )
        return self

    def weights_for(self, evaluator_id: str) -> tuple[float, ...]:
        return self.evaluator_weights.get(
            evaluator_id, self.pooled._require_weights()
        )

    def predict_trial(self, trial: PairwiseTrial) -> float:
        return self.pooled.predict_trial_with_weights(
            trial, self.weights_for(trial.evaluator_id)
        )

    def predict(self, trials: Iterable[PairwiseTrial]) -> list[float]:
        return [self.predict_trial(trial) for trial in trials]

    def known_evaluators(self) -> frozenset[str]:
        return frozenset(self.evaluator_weights)

    def parameters(self) -> Mapping[str, tuple[float, ...]]:
        return dict(self.evaluator_weights)
