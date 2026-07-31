"""Deterministic parametric layout and presentation-context generation."""

from __future__ import annotations

import random
from typing import Iterable

from .schemas import ContextSpec, LAYOUT_PARAMETERS, LayoutSpec


DEFAULT_TEMPLATES = ("split", "full_bleed", "column", "asymmetric")
DEFAULT_DOMAINS = ("editorial",)


def _van_der_corput(index: int, base: int) -> float:
    value = 0.0
    denominator = 1.0
    while index:
        index, remainder = divmod(index, base)
        denominator *= base
        value += remainder / denominator
    return value


def generate_layout_specs(
    count: int,
    *,
    seed: int = 0,
    templates: Iterable[str] = DEFAULT_TEMPLATES,
    domains: Iterable[str] = DEFAULT_DOMAINS,
) -> list[LayoutSpec]:
    """Generate a reproducible, low-discrepancy collection of layout anchors.

    Values are kept in ``[0.18, 0.82]`` so a default symmetric intervention of
    0.12 does not hit a boundary.  A Halton-style sequence gives more even
    parameter coverage than independent pseudorandom draws while the seeded
    offsets avoid making every generated dataset identical.
    """

    if count <= 0:
        raise ValueError("count must be positive")
    template_values = tuple(templates)
    domain_values = tuple(domains)
    if not template_values or not all(value.strip() for value in template_values):
        raise ValueError("templates must contain non-empty strings")
    if not domain_values or not all(value.strip() for value in domain_values):
        raise ValueError("domains must contain non-empty strings")

    primes = (2, 3, 5, 7, 11, 13, 17, 19)
    rng = random.Random(seed)
    offsets = [rng.random() for _ in LAYOUT_PARAMETERS]
    layouts: list[LayoutSpec] = []
    for item_index in range(count):
        sequence_index = item_index + 1
        normalized = [
            0.18
            + 0.64
            * ((_van_der_corput(sequence_index, base) + offset) % 1.0)
            for base, offset in zip(primes, offsets)
        ]
        values = dict(zip(LAYOUT_PARAMETERS, normalized))
        layouts.append(
            LayoutSpec(
                layout_id=f"layout:{item_index:04d}",
                content_id=f"content:{item_index:04d}",
                template=template_values[item_index % len(template_values)],
                domain=domain_values[item_index % len(domain_values)],
                **values,
            )
        )
    return layouts


def default_contexts() -> list[ContextSpec]:
    """Return three named presentation contexts with fixed numeric cues."""

    return [
        ContextSpec(
            context_id="context:neutral",
            publication="neutral",
            masthead_prestige=0.22,
            provenance_prestige=0.28,
            price_signal=0.25,
            presentation_polish=0.35,
        ),
        ContextSpec(
            context_id="context:editorial",
            publication="editorial",
            masthead_prestige=0.52,
            provenance_prestige=0.56,
            price_signal=0.48,
            presentation_polish=0.62,
        ),
        ContextSpec(
            context_id="context:luxury",
            publication="luxury",
            masthead_prestige=0.80,
            provenance_prestige=0.76,
            price_signal=0.82,
            presentation_polish=0.86,
        ),
    ]
