"""Evaluation metrics for preference accuracy and intervention geometry."""

from __future__ import annotations

import hashlib
import math
import random
from statistics import fmean
from typing import Iterable, Sequence

from .models import PooledBradleyTerry
from .schemas import Observation


def _validate_predictions(
    observations: Sequence[Observation], probabilities: Sequence[float]
) -> None:
    if not observations:
        raise ValueError("metrics require at least one observation")
    if len(observations) != len(probabilities):
        raise ValueError("observations and probabilities must have equal lengths")
    for probability in probabilities:
        if not math.isfinite(probability) or not 0.0 <= probability <= 1.0:
            raise ValueError("predicted probabilities must be finite and in [0, 1]")


def _pearson(left: Sequence[float], right: Sequence[float]) -> float | None:
    if len(left) != len(right) or len(left) < 2:
        return None
    left_mean = fmean(left)
    right_mean = fmean(right)
    numerator = sum(
        (a - left_mean) * (b - right_mean) for a, b in zip(left, right)
    )
    left_scale = math.sqrt(sum((value - left_mean) ** 2 for value in left))
    right_scale = math.sqrt(sum((value - right_mean) ** 2 for value in right))
    denominator = left_scale * right_scale
    if denominator <= 1e-15:
        return None
    return numerator / denominator


def pairwise_metrics(
    observations: Sequence[Observation],
    probabilities: Sequence[float],
    *,
    calibration_bins: int = 10,
) -> dict[str, float | int]:
    """Accuracy, proper scoring rules, and expected calibration error."""

    _validate_predictions(observations, probabilities)
    if calibration_bins <= 1:
        raise ValueError("calibration_bins must be greater than one")
    targets = [1.0 if item.choice_left else 0.0 for item in observations]
    accuracy = fmean(
        float((probability >= 0.5) == bool(target))
        for target, probability in zip(targets, probabilities)
    )
    brier = fmean(
        (probability - target) ** 2
        for target, probability in zip(targets, probabilities)
    )
    log_loss = fmean(
        -target * math.log(min(1.0 - 1e-12, max(1e-12, probability)))
        - (1.0 - target)
        * math.log(min(1.0 - 1e-12, max(1e-12, 1.0 - probability)))
        for target, probability in zip(targets, probabilities)
    )
    bins: list[list[tuple[float, float]]] = [
        [] for _ in range(calibration_bins)
    ]
    for target, probability in zip(targets, probabilities):
        index = min(calibration_bins - 1, int(probability * calibration_bins))
        bins[index].append((probability, target))
    ece = 0.0
    for values in bins:
        if values:
            confidence = fmean(value[0] for value in values)
            frequency = fmean(value[1] for value in values)
            ece += len(values) / len(observations) * abs(confidence - frequency)
    return {
        "n": len(observations),
        "accuracy": accuracy,
        "brier": brier,
        "log_loss": log_loss,
        "ece": ece,
    }


def intervention_delta_metrics(
    observations: Sequence[Observation], probabilities: Sequence[float]
) -> dict[str, float | int | None]:
    """Compare signed predicted and latent effects of each intervention.

    Synthetic ``choice_probability`` provides the latent reference.  The
    signed effect is positive when the high parameter value is preferred,
    regardless of which screen side showed it.
    """

    _validate_predictions(observations, probabilities)
    actual: list[float] = []
    predicted: list[float] = []
    for observation, probability_left in zip(observations, probabilities):
        if observation.choice_probability is None:
            continue
        actual_high = observation.probability_high
        assert actual_high is not None
        predicted_high = (
            probability_left
            if observation.trial.intervention.positive_on_left
            else 1.0 - probability_left
        )
        actual.append(2.0 * actual_high - 1.0)
        predicted.append(2.0 * predicted_high - 1.0)
    if not actual:
        raise ValueError(
            "intervention delta metrics need synthetic choice_probability values"
        )
    sign_accuracy = fmean(
        float((a >= 0.0) == (p >= 0.0)) for a, p in zip(actual, predicted)
    )
    return {
        "n": len(actual),
        "mae": fmean(abs(a - p) for a, p in zip(actual, predicted)),
        "rmse": math.sqrt(fmean((a - p) ** 2 for a, p in zip(actual, predicted))),
        "correlation": _pearson(actual, predicted),
        "sign_accuracy": sign_accuracy,
    }


def directional_alignment(
    observations: Sequence[Observation], probabilities: Sequence[float]
) -> dict[str, float | int | None]:
    """Cosine alignment of true and predicted multi-intervention directions."""

    _validate_predictions(observations, probabilities)
    grouped: dict[
        tuple[str, str, str, str], dict[str, list[tuple[float, float]]]
    ] = {}
    for observation, probability_left in zip(observations, probabilities):
        actual_high = observation.probability_high
        if actual_high is None:
            continue
        trial = observation.trial
        predicted_high = (
            probability_left
            if trial.intervention.positive_on_left
            else 1.0 - probability_left
        )
        key = (
            trial.evaluator_id,
            trial.anchor_id,
            trial.criterion,
            trial.left_context.publication,
        )
        grouped.setdefault(key, {}).setdefault(
            trial.intervention.variable, []
        ).append((2.0 * actual_high - 1.0, 2.0 * predicted_high - 1.0))

    cosines: list[float] = []
    for effects in grouped.values():
        if len(effects) < 2:
            continue
        actual_vector: list[float] = []
        predicted_vector: list[float] = []
        for variable in sorted(effects):
            actual_vector.append(fmean(pair[0] for pair in effects[variable]))
            predicted_vector.append(fmean(pair[1] for pair in effects[variable]))
        actual_norm = math.sqrt(sum(value * value for value in actual_vector))
        predicted_norm = math.sqrt(sum(value * value for value in predicted_vector))
        if actual_norm <= 1e-15 or predicted_norm <= 1e-15:
            continue
        cosine = sum(
            actual * predicted
            for actual, predicted in zip(actual_vector, predicted_vector)
        ) / (actual_norm * predicted_norm)
        cosines.append(min(1.0, max(-1.0, cosine)))
    if not cosines:
        return {
            "groups": 0,
            "mean_cosine": None,
            "mean_angle_degrees": None,
        }
    return {
        "groups": len(cosines),
        "mean_cosine": fmean(cosines),
        "mean_angle_degrees": fmean(
            math.degrees(math.acos(value)) for value in cosines
        ),
    }


def test_retest_reliability(
    observations: Sequence[Observation],
) -> dict[str, float | int | None]:
    """Agreement after normalizing away left/right presentation order."""

    grouped: dict[str, list[bool]] = {}
    for observation in observations:
        grouped.setdefault(
            observation.trial.logical_comparison_key(include_evaluator=True), []
        ).append(observation.preference_for_high)
    agreements: list[float] = []
    for values in grouped.values():
        if len(values) < 2:
            continue
        pairs = 0
        matches = 0
        for left_index in range(len(values)):
            for right_index in range(left_index + 1, len(values)):
                pairs += 1
                matches += values[left_index] == values[right_index]
        agreements.append(matches / pairs)
    if not agreements:
        return {"groups": 0, "agreement": None}
    return {"groups": len(agreements), "agreement": fmean(agreements)}


def _stable_seed(seed: int, evaluator_id: str) -> int:
    payload = f"{seed}\x1f{evaluator_id}".encode("utf-8")
    return int.from_bytes(hashlib.blake2b(payload, digest_size=8).digest(), "big")


def k_shot_adaptation_metrics(
    model: PooledBradleyTerry,
    observations: Sequence[Observation],
    *,
    k_values: Iterable[int] = (0, 1, 4, 16),
    seed: int = 0,
) -> dict[str, dict[str, float | int]]:
    """Evaluate few-shot adaptation to evaluators absent from model fitting.

    The largest requested support pool is reserved once per evaluator so all
    values of ``k`` are evaluated on the same query examples.
    """

    requested = tuple(sorted(set(k_values)))
    if not requested or requested[0] < 0:
        raise ValueError("k_values must contain non-negative integers")
    grouped: dict[str, list[Observation]] = {}
    for observation in observations:
        grouped.setdefault(observation.trial.evaluator_id, []).append(observation)
    max_k = max(requested)
    prepared: dict[str, tuple[list[Observation], list[Observation]]] = {}
    for evaluator_id, values in grouped.items():
        shuffled = list(values)
        random.Random(_stable_seed(seed, evaluator_id)).shuffle(shuffled)
        support_count = min(max_k, max(0, len(shuffled) - 1))
        support_pool = shuffled[:support_count]
        query = shuffled[support_count:]
        if query:
            prepared[evaluator_id] = (support_pool, query)
    if not prepared:
        raise ValueError("not enough observations for k-shot evaluation")

    report: dict[str, dict[str, float | int]] = {}
    for k in requested:
        all_query: list[Observation] = []
        all_predictions: list[float] = []
        used_support = 0
        for support_pool, query in prepared.values():
            support = support_pool[: min(k, len(support_pool))]
            weights = model.adapt(support)
            all_query.extend(query)
            all_predictions.extend(
                model.predict_trial_with_weights(item.trial, weights)
                for item in query
            )
            used_support += len(support)
        result = pairwise_metrics(all_query, all_predictions)
        result["evaluators"] = len(prepared)
        result["support_observations"] = used_support
        report[str(k)] = result
    return report
