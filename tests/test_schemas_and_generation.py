from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from judgment_geometry.interventions import generate_pairwise_trials, make_trial
from judgment_geometry.io import (
    read_observations,
    read_trials,
    write_observations,
    write_trials,
)
from judgment_geometry.layouts import (
    default_contexts,
    generate_layout_specs,
    layout_render_parameters,
)
from judgment_geometry.schemas import (
    CONTEXT_PARAMETERS,
    LAYOUT_PARAMETERS,
    LayoutSpec,
    PairwiseTrial,
)
from judgment_geometry.simulation import (
    generate_evaluator_profiles,
    simulate_observations,
)


class GenerationTests(unittest.TestCase):
    def test_layout_generation_is_deterministic_and_bounded(self) -> None:
        first = generate_layout_specs(12, seed=91)
        second = generate_layout_specs(12, seed=91)
        different = generate_layout_specs(12, seed=92)
        self.assertEqual(first, second)
        self.assertNotEqual(first, different)
        self.assertEqual(len({layout.layout_id for layout in first}), 12)
        for layout in first:
            for value in layout.feature_values():
                self.assertGreaterEqual(value, 0.18)
                self.assertLessEqual(value, 0.82)
            rendered = layout_render_parameters(layout)
            self.assertIn(rendered["text_align"], {"left", "center", "right"})

    def test_trial_changes_exactly_one_parameter_symmetrically(self) -> None:
        layout = generate_layout_specs(1, seed=2)[0]
        context = default_contexts()[1]
        for variable in LAYOUT_PARAMETERS + CONTEXT_PARAMETERS:
            trial = make_trial(
                layout=layout,
                context=context,
                evaluator_id="evaluator:test",
                criterion="beautiful",
                variable=variable,
                magnitude=0.1,
                positive_on_left=True,
                seed=3,
            )
            changed_layout = [
                name
                for name in LAYOUT_PARAMETERS
                if trial.left_layout.parameter(name)
                != trial.right_layout.parameter(name)
            ]
            changed_context = [
                name
                for name in CONTEXT_PARAMETERS
                if trial.left_context.parameter(name)
                != trial.right_context.parameter(name)
            ]
            self.assertEqual(changed_layout + changed_context, [variable])
            intervention = trial.intervention
            self.assertAlmostEqual(
                intervention.anchor_value,
                (intervention.low_value + intervention.high_value) / 2.0,
            )

    def test_trial_generation_has_complete_vectors_and_repetitions(self) -> None:
        layouts = generate_layout_specs(4, seed=4)
        trials = generate_pairwise_trials(
            layouts,
            evaluator_ids=["evaluator:a", "evaluator:b"],
            contexts=default_contexts(),
            comparisons_per_evaluator=24,
            repetitions=2,
            seed=5,
        )
        self.assertEqual(len(trials), 2 * 24 * 2)
        logical = {}
        for trial in trials:
            logical.setdefault(trial.logical_comparison_key(), []).append(trial)
        self.assertTrue(all(len(values) == 2 for values in logical.values()))
        self.assertEqual(len({trial.trial_id for trial in trials}), len(trials))

    def test_jsonl_round_trip_for_trials_and_observations(self) -> None:
        layouts = generate_layout_specs(4, seed=6)
        profiles = generate_evaluator_profiles(4, seed=7)
        trials = generate_pairwise_trials(
            layouts,
            evaluator_ids=[profile.evaluator_id for profile in profiles],
            contexts=default_contexts(),
            comparisons_per_evaluator=12,
            seed=8,
        )
        observations = simulate_observations(profiles, trials, seed=9)
        with tempfile.TemporaryDirectory() as directory:
            trial_path = Path(directory) / "trials.jsonl"
            response_path = Path(directory) / "responses.jsonl"
            self.assertEqual(write_trials(trial_path, trials), len(trials))
            self.assertEqual(
                write_observations(response_path, observations), len(observations)
            )
            self.assertEqual(read_trials(trial_path), trials)
            self.assertEqual(read_observations(response_path), observations)
            first = json.loads(trial_path.read_text().splitlines()[0])
            self.assertEqual(first["schema_version"], "1.0")
            self.assertNotIn("observation", first)

    def test_schema_rejects_out_of_range_parameter(self) -> None:
        value = generate_layout_specs(1)[0].to_dict()
        value["margin"] = 1.1
        with self.assertRaises(ValueError):
            LayoutSpec.from_dict(value)

    def test_record_rejects_unknown_schema_version(self) -> None:
        layout = generate_layout_specs(1)[0]
        trial = make_trial(
            layout=layout,
            context=default_contexts()[0],
            evaluator_id="evaluator:a",
            criterion="beautiful",
            variable="margin",
            positive_on_left=True,
        )
        record = trial.to_record()
        record["schema_version"] = "99"
        with self.assertRaises(ValueError):
            PairwiseTrial.from_record(record)


if __name__ == "__main__":
    unittest.main()
