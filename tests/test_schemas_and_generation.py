from __future__ import annotations

import json
from collections import Counter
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
    Intervention,
    LayoutSpec,
    Observation,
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

    def test_full_cycle_balances_criteria_contexts_variables_and_sides(self) -> None:
        trials = generate_pairwise_trials(
            generate_layout_specs(12, seed=40),
            evaluator_ids=["evaluator:a"],
            contexts=default_contexts(),
            comparisons_per_evaluator=108,
            repetitions=2,
            seed=41,
        )
        self.assertEqual(
            set(
                (
                    trial.criterion,
                    trial.left_context.publication,
                    trial.intervention.variable,
                )
                for trial in trials
            ),
            set(
                (criterion, context.publication, variable)
                for criterion in ("beautiful", "luxurious", "timeless")
                for context in default_contexts()
                for variable in LAYOUT_PARAMETERS + CONTEXT_PARAMETERS
            ),
        )
        self.assertEqual(
            set(Counter(trial.criterion for trial in trials).values()),
            {72},
        )
        self.assertEqual(
            set(Counter(trial.left_context.publication for trial in trials).values()),
            {72},
        )
        logical = {}
        for trial in trials:
            logical.setdefault(trial.logical_comparison_key(), []).append(trial)
        self.assertTrue(
            all(
                {trial.intervention.positive_on_left for trial in group}
                == {True, False}
                for group in logical.values()
            )
        )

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

    def test_observation_rejects_string_booleans_and_float_latency(self) -> None:
        trial = make_trial(
            layout=generate_layout_specs(1, seed=60)[0],
            context=default_contexts()[0],
            evaluator_id="evaluator:test",
            criterion="beautiful",
            variable="margin",
            positive_on_left=True,
        )
        with self.assertRaises(TypeError):
            Observation(
                trial=trial,
                choice_left="false",
                noticed=True,
                confidence=0.5,
                response_ms=900,
            )
        with self.assertRaises(ValueError):
            Observation(
                trial=trial,
                choice_left=False,
                noticed=True,
                confidence=0.5,
                response_ms=900.5,
            )
        record = Observation(
            trial=trial,
            choice_left=False,
            noticed=True,
            confidence=0.5,
            response_ms=900,
        ).to_record()
        record["observation"]["response_ms"] = 1.9
        with self.assertRaises(ValueError):
            Observation.from_record(record)
        trial_record = trial.to_record()
        trial_record["trial"]["session"] = 1.5
        with self.assertRaises(TypeError):
            PairwiseTrial.from_record(trial_record)

    def test_trial_record_rejects_undeclared_second_intervention(self) -> None:
        trial = make_trial(
            layout=generate_layout_specs(1, seed=61)[0],
            context=default_contexts()[0],
            evaluator_id="evaluator:test",
            criterion="beautiful",
            variable="margin",
            positive_on_left=True,
        )
        record = trial.to_record()
        record["trial"]["right_layout"]["contrast"] = (
            record["trial"]["right_layout"]["contrast"] + 0.05
        )
        with self.assertRaisesRegex(ValueError, "undeclared layout parameter"):
            PairwiseTrial.from_record(record)

    def test_intervention_rejects_coerced_boolean_and_numeric_types(self) -> None:
        trial = make_trial(
            layout=generate_layout_specs(1, seed=62)[0],
            context=default_contexts()[0],
            evaluator_id="evaluator:test",
            criterion="beautiful",
            variable="margin",
            positive_on_left=True,
        )
        value = trial.intervention.to_dict()
        value["positive_on_left"] = "false"
        with self.assertRaises(TypeError):
            Intervention.from_dict(value)
        value = trial.intervention.to_dict()
        value["magnitude"] = True
        with self.assertRaises(TypeError):
            Intervention.from_dict(value)


if __name__ == "__main__":
    unittest.main()
