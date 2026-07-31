from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from judgment_geometry.interventions import generate_pairwise_trials
from judgment_geometry.io import write_trials
from judgment_geometry.layouts import default_contexts, generate_layout_specs


SERVER_PATH = ROOT / "scripts" / "study_server.py"
SPEC = importlib.util.spec_from_file_location("study_server", SERVER_PATH)
assert SPEC is not None and SPEC.loader is not None
study_server = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(study_server)


def valid_payload(**overrides):
    payload = {
        "schema_version": "1.0",
        "session_id": "session_1234",
        "responses": [{"trial_id": "trial-1", "choice": "left"}],
    }
    payload.update(overrides)
    return payload


class StudyServerTest(unittest.TestCase):
    def test_valid_payload_is_normalized(self) -> None:
        payload = valid_payload(
            responses=[{"trialId": "trial-1", "choice": "right"}]
        )
        payload["sessionId"] = payload.pop("session_id")
        result = study_server.validate_payload(payload)
        self.assertEqual(result["session_id"], "session_1234")
        self.assertEqual(result["schema_version"], "1.0")
        self.assertIn("received_at", result)

    def test_payload_rejects_identifying_or_malformed_session_id(self) -> None:
        with self.assertRaisesRegex(ValueError, "session_id"):
            study_server.validate_payload(
                valid_payload(session_id="person@example.com")
            )

    def test_payload_rejects_unknown_choice(self) -> None:
        with self.assertRaisesRegex(ValueError, "invalid choice"):
            study_server.validate_payload(
                valid_payload(
                    responses=[{"trial_id": "trial-1", "choice": "maybe"}]
                )
            )

    def test_payload_rejects_unknown_schema_and_duplicate_trials(self) -> None:
        with self.assertRaisesRegex(ValueError, "unsupported schema"):
            study_server.validate_payload(
                valid_payload(schema_version="2.0")
            )
        with self.assertRaisesRegex(ValueError, "duplicate trial_id"):
            study_server.validate_payload(
                valid_payload(
                    responses=[
                        {"trial_id": "trial-1", "choice": "left"},
                        {"trial_id": "trial-1", "choice": "right"},
                    ]
                )
            )
        missing_schema = valid_payload()
        missing_schema.pop("schema_version")
        with self.assertRaisesRegex(ValueError, "unsupported schema"):
            study_server.validate_payload(missing_schema)

    def test_payload_rejects_fractional_integer_fields(self) -> None:
        with self.assertRaisesRegex(ValueError, "must be an integer"):
            study_server.validate_payload(
                valid_payload(
                    responses=[
                        {
                            "trial_id": "trial-1",
                            "choice": "left",
                            "response_ms": 1.5,
                        }
                    ]
                )
            )

    def test_payload_strips_unapproved_fields(self) -> None:
        result = study_server.validate_payload(
            valid_payload(
                cohort="novice",
                email="must-not-be-stored@example.com",
                responses=[
                    {
                        "trial_id": "trial-1",
                        "choice": "left",
                        "response_ms": 800,
                        "free_text": "must not be stored",
                    }
                ],
            )
        )
        self.assertNotIn("email", result)
        self.assertNotIn("free_text", result["responses"][0])
        self.assertEqual(result["cohort"], "novice")

    def test_attention_answers_are_scored_server_side(self) -> None:
        result = study_server.validate_payload(
            valid_payload(
                quality_checks=[
                    {
                        "check_id": "attention-01",
                        "choice": "right",
                        "expected_choice": "left",
                        "passed": False,
                    }
                ]
            )
        )
        self.assertEqual(
            result["quality_checks"][0],
            {
                "check_id": "attention-01",
                "choice": "right",
                "expected_choice": "right",
                "passed": True,
            },
        )

    def test_cohort_is_derived_from_coarse_source_bands(self) -> None:
        result = study_server.validate_payload(
            valid_payload(
                cohort="design_trained",
                paid_experience="under_one",
                formal_experience="under_two",
            )
        )
        self.assertEqual(result["cohort"], "novice")
        self.assertEqual(result["paid_experience"], "under_one")
        self.assertEqual(result["formal_experience"], "under_two")

    def test_encoded_private_paths_are_not_public(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            handler = study_server.handler_factory(root, root / "responses")
            self.assertFalse(handler._is_public_path("/data/%72esponses/file.json"))
            self.assertFalse(handler._is_public_path("/%2egit/config"))
            self.assertFalse(handler._is_public_path("/results/report.json"))
            self.assertTrue(handler._is_public_path("/web/app.js"))
            self.assertTrue(handler._is_public_path("/data/trials.json"))

    def test_atomic_write_round_trips_json(self) -> None:
        payload = {
            "session_id": "session_1234",
            "responses": [{"trial_id": "trial-1", "choice": "left"}],
        }
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "response.json"
            study_server.atomic_json_write(destination, payload)
            self.assertEqual(json.loads(destination.read_text()), payload)

    def test_manifest_registry_separates_assignment_arm_from_evaluator(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            manifest = Path(directory) / "trials.json"
            trials = generate_pairwise_trials(
                generate_layout_specs(2, seed=81),
                evaluator_ids=["arm:000", "arm:001"],
                contexts=[default_contexts()[0]],
                criteria=["beautiful"],
                variables=["margin"],
                comparisons_per_evaluator=1,
                repetitions=1,
                seed=82,
            )
            from dataclasses import replace

            trials = [
                replace(
                    trial,
                    assignment_arm=trial.evaluator_id,
                    evaluator_id="unassigned",
                )
                for trial in trials
            ]
            write_trials(manifest, trials)
            digest, registry = study_server.load_manifest_registry(manifest)

        self.assertEqual(len(digest), 64)
        self.assertEqual(
            registry,
            {
                trials[0].trial_id: "arm:000",
                trials[1].trial_id: "arm:001",
            },
        )

    def test_renderer_bundle_hash_changes_with_source(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in (
                "web/render_contract.js",
                "web/study_logic.js",
                "web/app.js",
                "web/styles.css",
            ):
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(relative)
            first = study_server.renderer_bundle_sha256(root)
            (root / "web/app.js").write_text("changed")
            second = study_server.renderer_bundle_sha256(root)

        self.assertEqual(len(first), 64)
        self.assertNotEqual(first, second)


if __name__ == "__main__":
    unittest.main()
