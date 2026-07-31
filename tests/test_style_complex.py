from __future__ import annotations

from dataclasses import replace
import math
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from judgment_geometry.complex import (
    OrientedEdge,
    StyleComplex,
    StyleFace,
    build_transformation_squares,
    edge_logits_from_potential,
    face_circulations,
    least_squares_potential,
    two_form_alignment,
)
from judgment_geometry.schemas import LayoutSpec


def make_anchor() -> LayoutSpec:
    return LayoutSpec(
        layout_id="anchor:editorial",
        content_id="article:one",
        template="feature",
        domain="editorial",
        margin=0.45,
        alignment=0.55,
        type_scale=0.62,
        whitespace=0.58,
        density=0.41,
        hierarchy=0.67,
        image_text_ratio=0.53,
        contrast=0.64,
    )


class StyleComplexTests(unittest.TestCase):
    def test_builds_canonical_oriented_squares_with_closed_incidence(self) -> None:
        complex_ = build_transformation_squares(
            make_anchor(),
            (("margin", "density"), ("whitespace", "contrast")),
            magnitude=0.1,
        )

        self.assertEqual(len(complex_.vertices), 8)
        self.assertEqual(len(complex_.edges), 8)
        self.assertEqual(len(complex_.faces), 2)
        self.assertEqual(len(complex_.vertex_by_id), 8)
        self.assertEqual(len(complex_.edge_by_id), 8)

        for face in complex_.faces:
            self.assertEqual(
                tuple(sign for _, sign in face.boundary), (1, 1, -1, -1)
            )
            self.assertEqual(
                tuple(
                    complex_.edge_by_id[edge_id].variable
                    for edge_id, _ in face.boundary
                ),
                (face.variables[0], face.variables[1]) * 2,
            )

            incidence = {vertex_id: 0 for vertex_id in face.vertex_cycle}
            for edge_id, sign in face.boundary:
                edge = complex_.edge_by_id[edge_id]
                incidence[edge.tail_id] -= sign
                incidence[edge.head_id] += sign
                tail = complex_.vertex_by_id[edge.tail_id].layout
                head = complex_.vertex_by_id[edge.head_id].layout
                self.assertGreater(
                    head.parameter(edge.variable), tail.parameter(edge.variable)
                )
            self.assertEqual(set(incidence.values()), {0})

    def test_construction_and_incidence_reject_ambiguous_cells(self) -> None:
        anchor = make_anchor()
        with self.assertRaisesRegex(ValueError, "distinct"):
            build_transformation_squares(anchor, (("margin", "margin"),))
        with self.assertRaisesRegex(ValueError, "duplicate transformation square"):
            build_transformation_squares(
                anchor, (("margin", "density"), ("density", "margin"))
            )
        with self.assertRaisesRegex(ValueError, "cannot build"):
            build_transformation_squares(
                replace(anchor, margin=0.0), (("margin", "density"),)
            )

        complex_ = build_transformation_squares(
            anchor, (("margin", "density"),)
        )
        face = complex_.faces[0]
        scrambled = StyleFace(
            face_id=face.face_id,
            anchor_id=face.anchor_id,
            variables=face.variables,
            vertex_cycle=face.vertex_cycle,
            boundary=(
                face.boundary[0],
                face.boundary[2],
                face.boundary[1],
                face.boundary[3],
            ),
        )
        with self.assertRaisesRegex(ValueError, "boundary"):
            StyleComplex(complex_.vertices, complex_.edges, (scrambled,))

        first = complex_.edges[0]
        wrong_variable = OrientedEdge(
            edge_id=first.edge_id,
            tail_id=first.tail_id,
            head_id=first.head_id,
            variable="contrast",
        )
        with self.assertRaisesRegex(ValueError, "must change exactly"):
            StyleComplex(
                complex_.vertices,
                (wrong_variable,) + complex_.edges[1:],
                complex_.faces,
            )

    def test_signed_face_circulation_obeys_boundary_orientation(self) -> None:
        complex_ = build_transformation_squares(
            make_anchor(), (("margin", "density"),)
        )
        edge_ids = [edge_id for edge_id, _ in complex_.faces[0].boundary]
        logits = dict(zip(edge_ids, (1.0, 2.0, 4.0, 8.0)))

        circulation = face_circulations(complex_, logits)

        self.assertAlmostEqual(circulation[complex_.faces[0].face_id], -9.0)
        with self.assertRaisesRegex(ValueError, "missing"):
            face_circulations(complex_, {edge_ids[0]: 1.0})
        invalid = dict(logits)
        invalid[edge_ids[0]] = math.inf
        with self.assertRaisesRegex(ValueError, "finite"):
            face_circulations(complex_, invalid)

    def test_scalar_interactions_still_have_zero_circulation(self) -> None:
        complex_ = build_transformation_squares(
            make_anchor(), (("margin", "density"),), magnitude=0.1
        )

        # This utility is deliberately non-additive. Mixed terms change
        # marginal effects, but a scalar utility's gradient is path-independent.
        utility = {}
        for vertex in complex_.vertices:
            x = vertex.layout.margin
            y = vertex.layout.density
            utility[vertex.vertex_id] = (
                1.7 * x - 0.8 * y + 4.2 * x * y + 0.9 * x * x * y
            )
        logits = edge_logits_from_potential(complex_, utility)

        circulation = face_circulations(complex_, logits)
        fit = least_squares_potential(complex_, logits)

        self.assertAlmostEqual(next(iter(circulation.values())), 0.0, places=14)
        self.assertTrue(fit.exact)
        self.assertTrue(fit.is_exact)
        self.assertLessEqual(fit.residual_energy, 1e-24)
        self.assertAlmostEqual(fit.gradient_fraction, 1.0)
        self.assertAlmostEqual(fit.residual_fraction, 0.0, places=15)
        gauge = fit.gauge_vertices[0]
        for vertex_id, value in fit.potentials.items():
            self.assertAlmostEqual(
                value, utility[vertex_id] - utility[gauge], places=12
            )

    def test_nonintegrable_loop_flow_has_residual_energy(self) -> None:
        complex_ = build_transformation_squares(
            make_anchor(), (("margin", "density"),)
        )
        utility = {
            vertex.vertex_id: 2.0 * vertex.layout.margin - vertex.layout.density
            for vertex in complex_.vertices
        }
        logits = edge_logits_from_potential(complex_, utility)
        perturbed_edge, boundary_sign = complex_.faces[0].boundary[0]
        logits[perturbed_edge] += 0.8

        circulation = face_circulations(complex_, logits)
        fit = least_squares_potential(complex_, logits)

        self.assertAlmostEqual(
            next(iter(circulation.values())), 0.8 * boundary_sign
        )
        self.assertFalse(fit.exact)
        self.assertGreater(fit.residual_energy, 0.0)
        self.assertGreater(fit.gradient_energy, 0.0)
        self.assertAlmostEqual(
            fit.gradient_fraction + fit.residual_fraction, 1.0, places=12
        )
        self.assertAlmostEqual(fit.orthogonality_error, 0.0, places=12)
        self.assertAlmostEqual(fit.energy_balance_error, 0.0, places=12)

    def test_least_squares_handles_weights_and_disconnected_squares(self) -> None:
        complex_ = build_transformation_squares(
            make_anchor(),
            (("margin", "density"), ("whitespace", "contrast")),
        )
        utility = {
            vertex.vertex_id: math.fsum(
                (index + 1) * value
                for index, value in enumerate(vertex.layout.feature_values())
            )
            for vertex in complex_.vertices
        }
        logits = edge_logits_from_potential(complex_, utility)
        weights = {
            edge.edge_id: 0.5 + index / 7.0
            for index, edge in enumerate(complex_.edges)
        }

        fit = least_squares_potential(complex_, logits, weights)

        self.assertTrue(fit.exact)
        self.assertEqual(len(fit.gauge_vertices), 2)
        self.assertTrue(
            all(fit.potentials[gauge] == 0.0 for gauge in fit.gauge_vertices)
        )
        for edge_id, observed in logits.items():
            self.assertAlmostEqual(
                fit.predicted_edge_logits[edge_id], observed, places=12
            )
        self.assertAlmostEqual(fit.orthogonality_error, 0.0, places=12)

        bad_weights = dict(weights)
        bad_weights[complex_.edges[0].edge_id] = 0.0
        with self.assertRaisesRegex(ValueError, "must be positive"):
            least_squares_potential(complex_, logits, bad_weights)

    def test_two_form_alignment_reports_error_and_degeneracy(self) -> None:
        human = {"f1": 1.0, "f2": -2.0, "f3": 0.5}
        model = {face_id: 2.0 * value for face_id, value in human.items()}

        alignment = two_form_alignment(human, model)

        self.assertEqual(alignment.n_faces, 3)
        self.assertAlmostEqual(alignment.cosine_similarity or 0.0, 1.0)
        self.assertAlmostEqual(alignment.pearson_correlation or 0.0, 1.0)
        self.assertAlmostEqual(
            alignment.mean_absolute_error, (1.0 + 2.0 + 0.5) / 3.0
        )
        self.assertAlmostEqual(
            alignment.root_mean_squared_error,
            math.sqrt((1.0 + 4.0 + 0.25) / 3.0),
        )
        self.assertAlmostEqual(alignment.sign_agreement, 1.0)

        degenerate = two_form_alignment(
            {"f1": 0.0, "f2": 0.0}, {"f1": 1.0, "f2": 1.0}
        )
        self.assertIsNone(degenerate.cosine_similarity)
        self.assertIsNone(degenerate.pearson_correlation)
        with self.assertRaisesRegex(ValueError, "keys do not match"):
            two_form_alignment({"f1": 1.0}, {"different": 1.0})
        with self.assertRaisesRegex(ValueError, "cannot be empty"):
            two_form_alignment({}, {})


if __name__ == "__main__":
    unittest.main()
