from __future__ import annotations

from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from judgment_geometry.interventions import generate_pairwise_trials, make_trial
from judgment_geometry.layouts import default_contexts, generate_layout_specs
from judgment_geometry.metrics import (
    directional_alignment,
    intervention_delta_metrics,
    k_shot_adaptation_metrics,
    pairwise_metrics,
    test_retest_reliability,
)
from judgment_geometry.models import (
    EvaluatorConditionedBradleyTerry,
    FeatureEncoder,
    PooledBradleyTerry,
)
from judgment_geometry.simulation import (
    generate_evaluator_profiles,
    probability_left,
    simulate_observations,
)
from judgment_geometry.splits import make_shift_splits


def make_dataset(*, repetitions: int = 2):
    layouts = generate_layout_specs(10, seed=101)
    profiles = generate_evaluator_profiles(8, seed=102)
    trials = generate_pairwise_trials(
        layouts,
        evaluator_ids=[profile.evaluator_id for profile in profiles],
        contexts=default_contexts(),
        comparisons_per_evaluator=72,
        repetitions=repetitions,
        seed=103,
    )
    return simulate_observations(profiles, trials, seed=104)


class SplitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.observations = make_dataset()
        cls.splits = make_shift_splits(cls.observations, seed=105)

    def test_all_explicit_shift_splits_exist_and_do_not_overlap(self) -> None:
        self.assertEqual(
            set(self.splits),
            {
                "iid",
                "artifact",
                "intervention",
                "evaluator",
                "context",
                "criterion",
                "compound",
            },
        )
        for split in self.splits.values():
            self.assertTrue(split.train_indices)
            self.assertTrue(split.test_indices)
            self.assertTrue(
                set(split.train_indices).isdisjoint(split.test_indices)
            )

    def test_each_shift_holds_out_the_claimed_factor(self) -> None:
        extractors = {
            "artifact": lambda item: item.trial.anchor_id,
            "intervention": lambda item: item.trial.intervention.variable,
            "evaluator": lambda item: item.trial.evaluator_id,
            "context": lambda item: item.trial.left_context.publication,
            "criterion": lambda item: item.trial.criterion,
        }
        for name, extractor in extractors.items():
            train, test = self.splits[name].materialize(self.observations)
            self.assertTrue(
                {extractor(item) for item in train}.isdisjoint(
                    extractor(item) for item in test
                ),
                name,
            )

    def test_iid_split_keeps_repetitions_together(self) -> None:
        split = self.splits["iid"]
        train, test = split.materialize(self.observations)
        train_keys = {
            item.trial.logical_comparison_key(include_evaluator=True)
            for item in train
        }
        test_keys = {
            item.trial.logical_comparison_key(include_evaluator=True)
            for item in test
        }
        self.assertTrue(train_keys.isdisjoint(test_keys))


class ModelAndMetricTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.observations = make_dataset()
        split = make_shift_splits(cls.observations, seed=106)["iid"]
        cls.train, cls.test = split.materialize(cls.observations)

    def test_pooled_model_fits_and_beats_constant_baseline(self) -> None:
        model = PooledBradleyTerry(epochs=180).fit(self.train)
        predicted = model.predict(item.trial for item in self.test)
        result = pairwise_metrics(self.test, predicted)
        constant = pairwise_metrics(self.test, [0.5] * len(self.test))
        self.assertLess(result["log_loss"], constant["log_loss"])
        self.assertLess(result["brier"], constant["brier"])

    def test_hierarchical_model_and_intervention_metrics(self) -> None:
        model = EvaluatorConditionedBradleyTerry(
            pooled_epochs=160, evaluator_epochs=100
        ).fit(self.train)
        probabilities = model.predict(item.trial for item in self.test)
        delta = intervention_delta_metrics(self.test, probabilities)
        direction = directional_alignment(self.test, probabilities)
        self.assertGreater(delta["correlation"], 0.25)
        self.assertGreater(delta["sign_accuracy"], 0.55)
        self.assertGreaterEqual(direction["groups"], 1)
        self.assertGreater(direction["mean_cosine"], 0.0)

    def test_reliability_normalizes_side_order(self) -> None:
        result = test_retest_reliability(self.observations)
        self.assertGreater(result["groups"], 0)
        self.assertGreaterEqual(result["agreement"], 0.5)

    def test_k_shot_adaptation_returns_fixed_query_metrics(self) -> None:
        split = make_shift_splits(self.observations, seed=107)["evaluator"]
        train, test = split.materialize(self.observations)
        model = PooledBradleyTerry(epochs=140).fit(train)
        result = k_shot_adaptation_metrics(
            model, test, k_values=(0, 1, 4), seed=108
        )
        self.assertEqual(set(result), {"0", "1", "4"})
        self.assertEqual(
            {value["n"] for value in result.values()},
            {result["0"]["n"]},
        )
        self.assertEqual(result["0"]["support_observations"], 0)
        self.assertGreater(result["4"]["support_observations"], 0)

    def test_context_changes_the_response_to_a_matched_layout_edit(self) -> None:
        layout = generate_layout_specs(1, seed=200)[0]
        neutral, _, luxury = default_contexts()
        profile = generate_evaluator_profiles(1, seed=201)[0]
        common = {
            "layout": layout,
            "evaluator_id": profile.evaluator_id,
            "criterion": "luxurious",
            "variable": "whitespace",
            "positive_on_left": True,
            "seed": 202,
        }
        neutral_trial = make_trial(context=neutral, **common)
        luxury_trial = make_trial(context=luxury, **common)

        self.assertNotAlmostEqual(
            probability_left(profile, neutral_trial),
            probability_left(profile, luxury_trial),
            places=8,
        )
        encoder = FeatureEncoder()
        self.assertNotEqual(
            encoder.difference(neutral_trial),
            encoder.difference(luxury_trial),
        )


if __name__ == "__main__":
    unittest.main()
