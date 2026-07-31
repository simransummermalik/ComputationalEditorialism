from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from judgment_geometry.interventions import generate_pairwise_trials
from judgment_geometry.io import write_trials
from judgment_geometry.layouts import default_contexts, generate_layout_specs


SCRIPT = ROOT / "scripts" / "analyze_responses.py"
SPEC = importlib.util.spec_from_file_location("analyze_responses", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
analysis = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(analysis)


def human_payload(**overrides):
    payload = {
        "schema_version": "1.0",
        "session_id": "session_1234",
        "cohort": "novice",
        "eligibility_adult": True,
        "consent_version": "test-consent-v1",
        "consented_at": "2026-07-31T00:00:00Z",
        "paid_experience": "under_one",
        "formal_experience": "under_two",
        "responses": [{"trial_id": "known", "choice": "left"}],
    }
    payload.update(overrides)
    return payload


class AnalyzeResponsesTest(unittest.TestCase):
    def test_normalize_and_summarize(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            response_dir = Path(directory)
            payload = human_payload(
                responses=[
                    {
                        "trial_id": "base",
                        "choice": "left",
                        "response_ms": 900,
                    },
                    {
                        "trial_id": "repeat",
                        "choice": "left",
                        "response_ms": 1100,
                    },
                    {
                        "trial_id": "attention",
                        "choice": "right",
                        "response_ms": 700,
                    },
                ]
            )
            (response_dir / "session.json").write_text(json.dumps(payload))
            metadata = {
                "base": {
                    "assignment_arm": "arm:001",
                    "criterion": "beautiful",
                    "left_context": {"publication": "control"},
                    "intervention": {
                        "variable": "margin",
                        "positive_on_left": True,
                    },
                },
                "repeat": {
                    "criterion": "beautiful",
                    "left_context": {"publication": "control"},
                    "intervention": {
                        "variable": "margin",
                        "positive_on_left": True,
                    },
                    "_repeat_of": "base",
                },
                "attention": {
                    "attention_check": True,
                    "expected_choice": "right",
                    "criterion": "beautiful",
                    "left_context": {"publication": "control"},
                    "intervention": {
                        "variable": "contrast",
                        "positive_on_left": False,
                    },
                },
            }
            sessions, rows = analysis.normalize_sessions(response_dir, metadata)
            report = analysis.summarize(sessions, rows)

        self.assertEqual(report["session_count"], 1)
        self.assertEqual(report["response_count"], 3)
        self.assertEqual(report["repeat_consistency"]["rate"], 1.0)
        self.assertEqual(report["attention_checks"]["rate"], 1.0)
        self.assertEqual(report["response_time_ms"]["median"], 900)
        self.assertEqual(rows[0]["evaluator_id"], "session_1234")
        self.assertEqual(rows[0]["assignment_arm"], "arm:001")

    def test_duplicate_sessions_keep_first_file_deterministically(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            response_dir = Path(directory)
            payload = human_payload(
                responses=[{"trial_id": "base", "choice": "left"}]
            )
            (response_dir / "a.json").write_text(json.dumps(payload))
            (response_dir / "b.json").write_text(json.dumps(payload))
            sessions, rows = analysis.normalize_sessions(
                response_dir,
                {"base": {"trial_id": "base"}},
            )
            self.assertEqual(len(sessions), 1)
            self.assertEqual(len(rows), 1)
            self.assertEqual(sessions[0]["source_file"], "a.json")
            self.assertEqual(sessions[0]["duplicate_files_skipped"], 1)

    def test_jsonl_manifest_normalizes_reversed_repeat_orientation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = root / "trials.json"
            trials = generate_pairwise_trials(
                generate_layout_specs(1, seed=72),
                evaluator_ids=["evaluator:001"],
                contexts=[default_contexts()[0]],
                criteria=["beautiful"],
                variables=["margin"],
                comparisons_per_evaluator=1,
                repetitions=2,
                seed=73,
            )
            write_trials(manifest, trials)
            metadata = analysis.load_trial_metadata(manifest)
            response_dir = root / "responses"
            response_dir.mkdir()
            (response_dir / "session.json").write_text(
                json.dumps(
                    human_payload(
                        responses=[
                            {
                                "trial_id": trials[0].trial_id,
                                "choice": (
                                    "left"
                                    if trials[0].intervention.positive_on_left
                                    else "right"
                                ),
                            },
                            {
                                "trial_id": trials[1].trial_id,
                                "choice": (
                                    "left"
                                    if trials[1].intervention.positive_on_left
                                    else "right"
                                ),
                            },
                        ]
                    )
                )
            )
            sessions, rows = analysis.normalize_sessions(response_dir, metadata)
            report = analysis.summarize(sessions, rows)

        self.assertEqual(rows[0]["preference_high"], True)
        self.assertEqual(rows[1]["preference_high"], True)
        self.assertEqual(report["repeat_consistency"]["rate"], 1.0)

    def test_unknown_trial_is_rejected_when_manifest_is_present(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            response_dir = Path(directory)
            (response_dir / "session.json").write_text(
                json.dumps(
                    human_payload(
                        responses=[
                            {"trial_id": "unknown", "choice": "left"}
                        ]
                    )
                )
            )
            with self.assertRaisesRegex(ValueError, "unknown trial_id"):
                analysis.normalize_sessions(
                    response_dir,
                    {"known": {"trial_id": "known"}},
                )

    def test_top_level_quality_checks_are_scored_from_known_answers(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            response_dir = Path(directory)
            (response_dir / "session.json").write_text(
                json.dumps(
                    human_payload(
                        quality_checks=[
                            {
                                "check_id": "attention-01",
                                "choice": "right",
                                "passed": False,
                                "expected_choice": "left",
                            },
                            {
                                "check_id": "attention-02",
                                "choice": "right",
                                "passed": True,
                            },
                        ],
                        responses=[
                            {"trial_id": "known", "choice": "left"}
                        ],
                    )
                )
            )
            sessions, rows = analysis.normalize_sessions(
                response_dir,
                {"known": {"trial_id": "known"}},
            )
            report = analysis.summarize(sessions, rows)

        self.assertEqual(report["attention_checks"]["correct"], 1)
        self.assertEqual(report["attention_checks"]["total"], 2)
        self.assertEqual(report["attention_checks"]["rate"], 0.5)

    def test_mixed_assignment_arms_and_fractional_latency_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            response_dir = Path(directory)
            response_file = response_dir / "session.json"
            response_file.write_text(
                json.dumps(
                    human_payload(
                        responses=[
                            {
                                "trial_id": "one",
                                "choice": "left",
                                "response_ms": 10,
                            },
                            {
                                "trial_id": "two",
                                "choice": "right",
                                "response_ms": 11,
                            },
                        ]
                    )
                )
            )
            with self.assertRaisesRegex(ValueError, "mix assignment arms"):
                analysis.normalize_sessions(
                    response_dir,
                    {
                        "one": {"trial_id": "one", "assignment_arm": "arm:one"},
                        "two": {"trial_id": "two", "assignment_arm": "arm:two"},
                    },
                )

            response_file.write_text(
                json.dumps(
                    human_payload(
                        responses=[
                            {
                                "trial_id": "one",
                                "choice": "left",
                                "response_ms": 10.5,
                            }
                        ]
                    )
                )
            )
            with self.assertRaisesRegex(ValueError, "invalid response_ms"):
                analysis.normalize_sessions(
                    response_dir,
                    {"one": {"trial_id": "one", "assignment_arm": "arm:one"}},
                )

    def test_human_contract_fields_are_required(self) -> None:
        cases = (
            (("schema_version",), "schema_version"),
            (("eligibility_adult",), "adult eligibility"),
            (("consent_version",), "consent linkage"),
            (("paid_experience", "formal_experience"), "experience bands"),
        )
        with tempfile.TemporaryDirectory() as directory:
            response_dir = Path(directory)
            response_file = response_dir / "session.json"
            for missing_fields, message in cases:
                with self.subTest(missing_fields=missing_fields):
                    payload = human_payload()
                    for field in missing_fields:
                        payload.pop(field)
                    response_file.write_text(json.dumps(payload))
                    with self.assertRaisesRegex(ValueError, message):
                        analysis.normalize_sessions(
                            response_dir,
                            {"known": {"trial_id": "known"}},
                        )


if __name__ == "__main__":
    unittest.main()
