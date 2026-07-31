"""Validated data structures for the judgment-geometry benchmark.

The benchmark keeps the artifact, presentation context, intervention, trial,
and response separate.  That separation is important: changing a masthead is
not the same kind of shift as changing a layout margin, even if both are
represented by continuous parameters.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, fields, replace
import math
from typing import Any, ClassVar, Mapping


SCHEMA_VERSION = "1.0"

LAYOUT_PARAMETERS = (
    "margin",
    "alignment",
    "type_scale",
    "whitespace",
    "density",
    "hierarchy",
    "image_text_ratio",
    "contrast",
)

CONTEXT_PARAMETERS = (
    "masthead_prestige",
    "provenance_prestige",
    "price_signal",
    "presentation_polish",
)

STRUCTURAL_PARAMETERS = frozenset(
    {
        "margin",
        "alignment",
        "type_scale",
        "whitespace",
        "density",
        "hierarchy",
        "image_text_ratio",
    }
)


def _validate_unit_interval(owner: str, values: Mapping[str, float]) -> None:
    for name, value in values.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{owner}.{name} must be a number")
        if not math.isfinite(float(value)) or not 0.0 <= float(value) <= 1.0:
            raise ValueError(f"{owner}.{name} must be finite and in [0, 1]")


def _require_text(owner: str, values: Mapping[str, str]) -> None:
    for name, value in values.items():
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{owner}.{name} must be a non-empty string")


@dataclass(frozen=True, slots=True)
class LayoutSpec:
    """A deterministic, renderer-independent editorial layout specification."""

    layout_id: str
    content_id: str
    template: str
    domain: str
    margin: float
    alignment: float
    type_scale: float
    whitespace: float
    density: float
    hierarchy: float
    image_text_ratio: float
    contrast: float

    parameter_names: ClassVar[tuple[str, ...]] = LAYOUT_PARAMETERS

    def __post_init__(self) -> None:
        _require_text(
            "LayoutSpec",
            {
                "layout_id": self.layout_id,
                "content_id": self.content_id,
                "template": self.template,
                "domain": self.domain,
            },
        )
        _validate_unit_interval(
            "LayoutSpec",
            {name: getattr(self, name) for name in self.parameter_names},
        )

    def parameter(self, name: str) -> float:
        if name not in self.parameter_names:
            raise KeyError(f"unknown layout parameter: {name}")
        return float(getattr(self, name))

    def with_parameter(self, name: str, value: float, *, variant_id: str) -> "LayoutSpec":
        if name not in self.parameter_names:
            raise KeyError(f"unknown layout parameter: {name}")
        return replace(self, layout_id=variant_id, **{name: float(value)})

    def feature_values(self) -> tuple[float, ...]:
        return tuple(self.parameter(name) for name in self.parameter_names)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "LayoutSpec":
        return cls(**{field.name: value[field.name] for field in fields(cls)})


@dataclass(frozen=True, slots=True)
class ContextSpec:
    """Presentation and status cues shown around an otherwise fixed artifact."""

    context_id: str
    publication: str
    masthead_prestige: float
    provenance_prestige: float
    price_signal: float
    presentation_polish: float

    parameter_names: ClassVar[tuple[str, ...]] = CONTEXT_PARAMETERS

    def __post_init__(self) -> None:
        _require_text(
            "ContextSpec",
            {"context_id": self.context_id, "publication": self.publication},
        )
        _validate_unit_interval(
            "ContextSpec",
            {name: getattr(self, name) for name in self.parameter_names},
        )

    def parameter(self, name: str) -> float:
        if name not in self.parameter_names:
            raise KeyError(f"unknown context parameter: {name}")
        return float(getattr(self, name))

    def with_parameter(self, name: str, value: float, *, variant_id: str) -> "ContextSpec":
        if name not in self.parameter_names:
            raise KeyError(f"unknown context parameter: {name}")
        return replace(self, context_id=variant_id, **{name: float(value)})

    def feature_values(self) -> tuple[float, ...]:
        return tuple(self.parameter(name) for name in self.parameter_names)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "ContextSpec":
        return cls(**{field.name: value[field.name] for field in fields(cls)})


@dataclass(frozen=True, slots=True)
class Intervention:
    """A symmetric intervention around one anchor parameter value."""

    intervention_id: str
    family: str
    variable: str
    magnitude: float
    anchor_value: float
    low_value: float
    high_value: float
    positive_on_left: bool

    def __post_init__(self) -> None:
        _require_text(
            "Intervention",
            {
                "intervention_id": self.intervention_id,
                "family": self.family,
                "variable": self.variable,
            },
        )
        if self.family not in {"structural", "surface", "context"}:
            raise ValueError("Intervention.family must be structural, surface, or context")
        valid_variables = set(LAYOUT_PARAMETERS) | set(CONTEXT_PARAMETERS)
        if self.variable not in valid_variables:
            raise ValueError(f"unknown intervention variable: {self.variable}")
        _validate_unit_interval(
            "Intervention",
            {
                "anchor_value": self.anchor_value,
                "low_value": self.low_value,
                "high_value": self.high_value,
            },
        )
        if isinstance(self.magnitude, bool) or not isinstance(
            self.magnitude, (int, float)
        ):
            raise TypeError("Intervention.magnitude must be a number")
        if not math.isfinite(float(self.magnitude)) or self.magnitude <= 0.0:
            raise ValueError("Intervention.magnitude must be positive and finite")
        if not isinstance(self.positive_on_left, bool):
            raise TypeError("Intervention.positive_on_left must be boolean")
        if not self.low_value < self.high_value:
            raise ValueError("Intervention.low_value must be below high_value")
        if not self.low_value <= self.anchor_value <= self.high_value:
            raise ValueError("Intervention anchor must lie between low and high values")
        expected_family = (
            "context"
            if self.variable in CONTEXT_PARAMETERS
            else "structural"
            if self.variable in STRUCTURAL_PARAMETERS
            else "surface"
        )
        if self.family != expected_family:
            raise ValueError(
                f"{self.variable} is a {expected_family} intervention, not {self.family}"
            )

    @property
    def signed_span(self) -> float:
        """High-minus-low span, positive when the high value appears on the left."""

        span = self.high_value - self.low_value
        return span if self.positive_on_left else -span

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "Intervention":
        return cls(**{field.name: value[field.name] for field in fields(cls)})


@dataclass(frozen=True, slots=True)
class PairwiseTrial:
    """One item-matched, pairwise comparison."""

    trial_id: str
    anchor_id: str
    left_layout: LayoutSpec
    right_layout: LayoutSpec
    left_context: ContextSpec
    right_context: ContextSpec
    intervention: Intervention
    evaluator_id: str
    criterion: str
    session: int
    repetition: int
    seed: int
    assignment_arm: str | None = None

    def __post_init__(self) -> None:
        _require_text(
            "PairwiseTrial",
            {
                "trial_id": self.trial_id,
                "anchor_id": self.anchor_id,
                "evaluator_id": self.evaluator_id,
                "criterion": self.criterion,
            },
        )
        for name, value in {
            "session": self.session,
            "repetition": self.repetition,
            "seed": self.seed,
        }.items():
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError(f"PairwiseTrial.{name} must be an integer")
        if self.assignment_arm is not None and (
            not isinstance(self.assignment_arm, str)
            or not self.assignment_arm.strip()
        ):
            raise ValueError(
                "PairwiseTrial.assignment_arm must be a non-empty string when set"
            )
        if self.session < 0 or self.repetition < 0:
            raise ValueError("session and repetition must be non-negative")
        midpoint = (
            self.intervention.low_value + self.intervention.high_value
        ) / 2.0
        half_span = (
            self.intervention.high_value - self.intervention.low_value
        ) / 2.0
        if not math.isclose(
            self.intervention.anchor_value, midpoint, abs_tol=1e-12
        ):
            raise ValueError("intervention anchor must be the low/high midpoint")
        if not math.isclose(
            self.intervention.magnitude, half_span, abs_tol=1e-12
        ):
            raise ValueError("intervention magnitude must equal half the span")
        for field_name in ("content_id", "template", "domain"):
            if getattr(self.left_layout, field_name) != getattr(
                self.right_layout, field_name
            ):
                raise ValueError(
                    f"left/right layouts differ in non-intervened {field_name}"
                )
        if self.left_context.publication != self.right_context.publication:
            raise ValueError("left/right contexts differ in publication")

        if self.intervention.variable in LAYOUT_PARAMETERS:
            left = self.left_layout.parameter(self.intervention.variable)
            right = self.right_layout.parameter(self.intervention.variable)
            for name in LAYOUT_PARAMETERS:
                if name != self.intervention.variable and not math.isclose(
                    self.left_layout.parameter(name),
                    self.right_layout.parameter(name),
                    abs_tol=1e-12,
                ):
                    raise ValueError(
                        f"undeclared layout parameter differs: {name}"
                    )
            for name in CONTEXT_PARAMETERS:
                if not math.isclose(
                    self.left_context.parameter(name),
                    self.right_context.parameter(name),
                    abs_tol=1e-12,
                ):
                    raise ValueError(
                        f"context differs during layout intervention: {name}"
                    )
        else:
            left = self.left_context.parameter(self.intervention.variable)
            right = self.right_context.parameter(self.intervention.variable)
            for name in LAYOUT_PARAMETERS:
                if not math.isclose(
                    self.left_layout.parameter(name),
                    self.right_layout.parameter(name),
                    abs_tol=1e-12,
                ):
                    raise ValueError(
                        f"layout differs during context intervention: {name}"
                    )
            for name in CONTEXT_PARAMETERS:
                if name != self.intervention.variable and not math.isclose(
                    self.left_context.parameter(name),
                    self.right_context.parameter(name),
                    abs_tol=1e-12,
                ):
                    raise ValueError(
                        f"undeclared context parameter differs: {name}"
                    )
        expected_left = (
            self.intervention.high_value
            if self.intervention.positive_on_left
            else self.intervention.low_value
        )
        expected_right = (
            self.intervention.low_value
            if self.intervention.positive_on_left
            else self.intervention.high_value
        )
        if not math.isclose(left, expected_left, abs_tol=1e-12):
            raise ValueError("left variant does not match intervention orientation")
        if not math.isclose(right, expected_right, abs_tol=1e-12):
            raise ValueError("right variant does not match intervention orientation")

    def logical_comparison_key(self, *, include_evaluator: bool = True) -> str:
        """Key shared by test-retest presentations regardless of side order."""

        parts = [
            self.anchor_id,
            self.left_context.publication,
            self.criterion,
            self.intervention.variable,
            f"{self.intervention.low_value:.6f}",
            f"{self.intervention.high_value:.6f}",
        ]
        if include_evaluator:
            if self.assignment_arm is not None:
                parts.insert(0, self.assignment_arm)
            parts.insert(0, self.evaluator_id)
        return "|".join(parts)

    def to_dict(self) -> dict[str, Any]:
        value = {
            "trial_id": self.trial_id,
            "anchor_id": self.anchor_id,
            "left_layout": self.left_layout.to_dict(),
            "right_layout": self.right_layout.to_dict(),
            "left_context": self.left_context.to_dict(),
            "right_context": self.right_context.to_dict(),
            "intervention": self.intervention.to_dict(),
            "evaluator_id": self.evaluator_id,
            "criterion": self.criterion,
            "session": self.session,
            "repetition": self.repetition,
            "seed": self.seed,
        }
        if self.assignment_arm is not None:
            value["assignment_arm"] = self.assignment_arm
        return value

    def to_record(self) -> dict[str, Any]:
        return {"schema_version": SCHEMA_VERSION, "trial": self.to_dict()}

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "PairwiseTrial":
        return cls(
            trial_id=value["trial_id"],
            anchor_id=value["anchor_id"],
            left_layout=LayoutSpec.from_dict(value["left_layout"]),
            right_layout=LayoutSpec.from_dict(value["right_layout"]),
            left_context=ContextSpec.from_dict(value["left_context"]),
            right_context=ContextSpec.from_dict(value["right_context"]),
            intervention=Intervention.from_dict(value["intervention"]),
            evaluator_id=value["evaluator_id"],
            criterion=value["criterion"],
            session=value["session"],
            repetition=value["repetition"],
            seed=value["seed"],
            assignment_arm=value.get("assignment_arm"),
        )

    @classmethod
    def from_record(cls, value: Mapping[str, Any]) -> "PairwiseTrial":
        version = value.get("schema_version")
        if version != SCHEMA_VERSION:
            raise ValueError(f"unsupported schema version: {version!r}")
        return cls.from_dict(value["trial"])


@dataclass(frozen=True, slots=True)
class Observation:
    """A response to one pairwise trial.

    ``choice_probability`` is optional ground truth used by the synthetic
    benchmark.  A human-data collection pipeline should omit it.
    """

    trial: PairwiseTrial
    choice_left: bool
    noticed: bool
    confidence: float
    response_ms: int
    choice_probability: float | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.choice_left, bool):
            raise TypeError("Observation.choice_left must be boolean")
        if not isinstance(self.noticed, bool):
            raise TypeError("Observation.noticed must be boolean")
        _validate_unit_interval("Observation", {"confidence": self.confidence})
        if self.choice_probability is not None:
            _validate_unit_interval(
                "Observation", {"choice_probability": self.choice_probability}
            )
        if (
            isinstance(self.response_ms, bool)
            or not isinstance(self.response_ms, int)
            or self.response_ms <= 0
        ):
            raise ValueError("Observation.response_ms must be a positive integer")

    @property
    def preference_for_high(self) -> bool:
        return (
            self.choice_left
            if self.trial.intervention.positive_on_left
            else not self.choice_left
        )

    @property
    def probability_high(self) -> float | None:
        if self.choice_probability is None:
            return None
        return (
            self.choice_probability
            if self.trial.intervention.positive_on_left
            else 1.0 - self.choice_probability
        )

    def to_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {
            "choice_left": self.choice_left,
            "noticed": self.noticed,
            "confidence": self.confidence,
            "response_ms": self.response_ms,
        }
        if self.choice_probability is not None:
            result["choice_probability"] = self.choice_probability
        return result

    def to_record(self) -> dict[str, Any]:
        return {
            "schema_version": SCHEMA_VERSION,
            "trial": self.trial.to_dict(),
            "observation": self.to_dict(),
        }

    @classmethod
    def from_record(cls, value: Mapping[str, Any]) -> "Observation":
        version = value.get("schema_version")
        if version != SCHEMA_VERSION:
            raise ValueError(f"unsupported schema version: {version!r}")
        response = value["observation"]
        return cls(
            trial=PairwiseTrial.from_dict(value["trial"]),
            choice_left=response["choice_left"],
            noticed=response["noticed"],
            confidence=response["confidence"],
            response_ms=response["response_ms"],
            choice_probability=(
                response["choice_probability"]
                if "choice_probability" in response
                else None
            ),
        )
