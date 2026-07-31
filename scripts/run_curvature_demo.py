#!/usr/bin/env python3
"""Demonstrate zero versus nonzero circulation on one style square.

The integrable field is constructed as the discrete gradient of an explicit
vertex potential.  The nonintegrable field changes one oriented edge logit,
which creates circulation around the square and nonzero residual energy in a
least-squares potential fit.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys
from typing import Any, Mapping


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY_ROOT / "src"))

from judgment_geometry.complex import (  # noqa: E402
    PotentialFit,
    StyleComplex,
    build_transformation_squares,
    face_circulations,
    least_squares_potential,
)
from judgment_geometry.io import write_json  # noqa: E402
from judgment_geometry.layouts import generate_layout_specs  # noqa: E402
from judgment_geometry.schemas import LAYOUT_PARAMETERS  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Write a JSON demonstration of integrable and nonintegrable "
            "oriented edge fields on a controlled transformation square."
        )
    )
    parser.add_argument(
        "--report",
        "--output",
        dest="report",
        type=Path,
        required=True,
        help="JSON report destination.",
    )
    parser.add_argument("--seed", type=int, default=20260731)
    parser.add_argument(
        "--x-variable", choices=LAYOUT_PARAMETERS, default="margin"
    )
    parser.add_argument(
        "--y-variable", choices=LAYOUT_PARAMETERS, default="contrast"
    )
    parser.add_argument("--magnitude", type=float, default=0.12)
    parser.add_argument(
        "--perturbation",
        type=float,
        default=0.5,
        help="Signed logit added to one oriented edge in the nonintegrable field.",
    )
    parser.add_argument(
        "--tolerance",
        type=float,
        default=1e-10,
        help="Absolute circulation above which nonintegrability is detected.",
    )
    return parser


def _validate_parameters(
    *,
    x_variable: str,
    y_variable: str,
    magnitude: float,
    perturbation: float,
    tolerance: float,
) -> None:
    if x_variable == y_variable:
        raise ValueError("x-variable and y-variable must be distinct")
    if not math.isfinite(magnitude) or not 0.0 < magnitude <= 0.5:
        raise ValueError("magnitude must be finite and in (0, 0.5]")
    if not math.isfinite(perturbation) or perturbation == 0.0:
        raise ValueError("perturbation must be finite and nonzero")
    if not math.isfinite(tolerance) or tolerance < 0.0:
        raise ValueError("tolerance must be finite and non-negative")


def _sorted_numbers(values: Mapping[str, float]) -> dict[str, float]:
    return {key: float(values[key]) for key in sorted(values)}


def _potential_fit_record(fit: PotentialFit) -> dict[str, Any]:
    return {
        "potentials": _sorted_numbers(fit.potentials),
        "predicted_edge_logits": _sorted_numbers(fit.predicted_edge_logits),
        "residuals": _sorted_numbers(fit.residuals),
        "total_energy": float(fit.total_energy),
        "gradient_energy": float(fit.gradient_energy),
        "residual_energy": float(fit.residual_energy),
        "gradient_fraction": float(fit.gradient_fraction),
        "residual_fraction": float(fit.residual_fraction),
        "exact": bool(fit.exact),
    }


def _complex_record(
    complex_: StyleComplex, *, x_variable: str, y_variable: str
) -> dict[str, Any]:
    return {
        "vertex_count": len(complex_.vertices),
        "edge_count": len(complex_.edges),
        "face_count": len(complex_.faces),
        "vertices": [
            {
                "vertex_id": vertex.vertex_id,
                "coordinates": {
                    x_variable: vertex.layout.parameter(x_variable),
                    y_variable: vertex.layout.parameter(y_variable),
                },
            }
            for vertex in sorted(complex_.vertices, key=lambda item: item.vertex_id)
        ],
        "edges": [
            {
                "edge_id": edge.edge_id,
                "tail_id": edge.tail_id,
                "head_id": edge.head_id,
                "variable": edge.variable,
            }
            for edge in sorted(complex_.edges, key=lambda item: item.edge_id)
        ],
        "faces": [
            {
                "face_id": face.face_id,
                "anchor_id": face.anchor_id,
                "variables": list(face.variables),
                "vertex_cycle": list(face.vertex_cycle),
                "boundary": [list(term) for term in face.boundary],
            }
            for face in sorted(complex_.faces, key=lambda item: item.face_id)
        ],
    }


def _field_record(
    *,
    complex_: StyleComplex,
    edge_logits: Mapping[str, float],
    tolerance: float,
) -> dict[str, Any]:
    circulations = face_circulations(complex_, edge_logits)
    maximum = max((abs(value) for value in circulations.values()), default=0.0)
    return {
        "edge_logits": _sorted_numbers(edge_logits),
        "face_circulations": _sorted_numbers(circulations),
        "max_abs_circulation": float(maximum),
        "nonintegrability_detected": bool(maximum > tolerance),
        "potential_fit": _potential_fit_record(
            least_squares_potential(complex_, edge_logits)
        ),
    }


def build_demo_report(
    *,
    seed: int = 20260731,
    x_variable: str = "margin",
    y_variable: str = "contrast",
    magnitude: float = 0.12,
    perturbation: float = 0.5,
    tolerance: float = 1e-10,
) -> dict[str, Any]:
    """Build a deterministic one-square curvature demonstration report."""

    _validate_parameters(
        x_variable=x_variable,
        y_variable=y_variable,
        magnitude=magnitude,
        perturbation=perturbation,
        tolerance=tolerance,
    )
    anchor = generate_layout_specs(1, seed=seed)[0]
    complex_ = build_transformation_squares(
        anchor,
        variable_pairs=((x_variable, y_variable),),
        magnitude=magnitude,
    )
    if len(complex_.faces) != 1:
        raise RuntimeError("the demo requires exactly one transformation square")

    # Any scalar on vertices induces an exact edge field under the public
    # orientation convention: logit(tail -> head) = u(head) - u(tail).
    potential = {}
    for vertex in complex_.vertices:
        x_value = vertex.layout.parameter(x_variable)
        y_value = vertex.layout.parameter(y_variable)
        # Deliberately nonlinear and non-additive. A strong mixed term changes
        # the marginal effect of each style variable, but the induced edge
        # field is still a scalar gradient and must circulate to zero.
        potential[vertex.vertex_id] = (
            1.25 * x_value
            - 0.75 * y_value
            + 2.40 * x_value * y_value
            + 0.80 * x_value * x_value * y_value
        )
    integrable_logits = {
        edge.edge_id: potential[edge.head_id] - potential[edge.tail_id]
        for edge in complex_.edges
    }
    integrable = _field_record(
        complex_=complex_, edge_logits=integrable_logits, tolerance=tolerance
    )
    integrable["construction"] = (
        "discrete gradient of a nonlinear scalar potential with mixed terms"
    )
    integrable["source_potential"] = _sorted_numbers(potential)
    v00, v10, v11, v01 = complex_.faces[0].vertex_cycle
    integrable["scalar_utility_mixed_difference"] = float(
        potential[v11] - potential[v10] - potential[v01] + potential[v00]
    )

    perturbed_edge = min(complex_.edges, key=lambda item: item.edge_id)
    nonintegrable_logits = dict(integrable_logits)
    nonintegrable_logits[perturbed_edge.edge_id] += perturbation
    nonintegrable = _field_record(
        complex_=complex_, edge_logits=nonintegrable_logits, tolerance=tolerance
    )
    nonintegrable["construction"] = "integrable field plus one edge perturbation"
    nonintegrable["perturbed_edge_id"] = perturbed_edge.edge_id
    nonintegrable["perturbation"] = float(perturbation)

    checks = {
        "integrable_zero_circulation": not integrable[
            "nonintegrability_detected"
        ],
        "integrable_exact_potential_fit": integrable["potential_fit"]["exact"],
        "interaction_coexists_with_zero_circulation": (
            abs(integrable["scalar_utility_mixed_difference"]) > tolerance
            and not integrable["nonintegrability_detected"]
        ),
        "nonintegrable_circulation_detected": nonintegrable[
            "nonintegrability_detected"
        ],
        "nonintegrable_has_residual_energy": (
            nonintegrable["potential_fit"]["residual_energy"] > tolerance**2
        ),
    }
    checks["all_passed"] = all(checks.values())
    return {
        "schema_version": "1.0",
        "demo": "square-circulation",
        "api_module": "judgment_geometry.complex",
        "convention": {
            "edge_logit": "u(head) - u(tail)",
            "positive_vertex_cycle": "(v00, v10, v11, v01)",
            "circulation": "signed sum of oriented edge logits on the face boundary",
        },
        "config": {
            "seed": seed,
            "variables": [x_variable, y_variable],
            "magnitude": float(magnitude),
            "perturbation": float(perturbation),
            "tolerance": float(tolerance),
        },
        "complex": _complex_record(
            complex_, x_variable=x_variable, y_variable=y_variable
        ),
        "integrable": integrable,
        "nonintegrable": nonintegrable,
        "checks": checks,
    }


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        report = build_demo_report(
            seed=args.seed,
            x_variable=args.x_variable,
            y_variable=args.y_variable,
            magnitude=args.magnitude,
            perturbation=args.perturbation,
            tolerance=args.tolerance,
        )
    except ValueError as error:
        parser.error(str(error))
    write_json(args.report, report)
    print(
        json.dumps(
            {
                "report": str(args.report.resolve()),
                "checks": report["checks"],
                "integrable_max_abs_circulation": report["integrable"][
                    "max_abs_circulation"
                ],
                "nonintegrable_max_abs_circulation": report["nonintegrable"][
                    "max_abs_circulation"
                ],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if report["checks"]["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
