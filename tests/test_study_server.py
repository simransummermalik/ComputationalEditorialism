from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SERVER_PATH = Path(__file__).resolve().parents[1] / "scripts" / "study_server.py"
SPEC = importlib.util.spec_from_file_location("study_server", SERVER_PATH)
assert SPEC is not None and SPEC.loader is not None
study_server = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(study_server)


class StudyServerTest(unittest.TestCase):
    def test_valid_payload_is_normalized(self) -> None:
        result = study_server.validate_payload(
            {
                "sessionId": "session_1234",
                "responses": [{"trialId": "trial-1", "choice": "right"}],
            }
        )
        self.assertEqual(result["session_id"], "session_1234")
        self.assertEqual(result["schema_version"], "1.0")
        self.assertIn("received_at", result)

    def test_payload_rejects_identifying_or_malformed_session_id(self) -> None:
        with self.assertRaisesRegex(ValueError, "session_id"):
            study_server.validate_payload(
                {
                    "session_id": "person@example.com",
                    "responses": [{"trial_id": "trial-1", "choice": "left"}],
                }
            )

    def test_payload_rejects_unknown_choice(self) -> None:
        with self.assertRaisesRegex(ValueError, "invalid choice"):
            study_server.validate_payload(
                {
                    "session_id": "session_1234",
                    "responses": [{"trial_id": "trial-1", "choice": "maybe"}],
                }
            )

    def test_payload_rejects_unknown_schema_and_duplicate_trials(self) -> None:
        with self.assertRaisesRegex(ValueError, "unsupported schema"):
            study_server.validate_payload(
                {
                    "schema_version": "2.0",
                    "session_id": "session_1234",
                    "responses": [{"trial_id": "trial-1", "choice": "left"}],
                }
            )
        with self.assertRaisesRegex(ValueError, "duplicate trial_id"):
            study_server.validate_payload(
                {
                    "session_id": "session_1234",
                    "responses": [
                        {"trial_id": "trial-1", "choice": "left"},
                        {"trial_id": "trial-1", "choice": "right"},
                    ],
                }
            )

    def test_payload_rejects_fractional_integer_fields(self) -> None:
        with self.assertRaisesRegex(ValueError, "must be an integer"):
            study_server.validate_payload(
                {
                    "session_id": "session_1234",
                    "responses": [
                        {
                            "trial_id": "trial-1",
                            "choice": "left",
                            "response_ms": 1.5,
                        }
                    ],
                }
            )

    def test_payload_strips_unapproved_fields(self) -> None:
        result = study_server.validate_payload(
            {
                "session_id": "session_1234",
                "cohort": "novice",
                "email": "must-not-be-stored@example.com",
                "responses": [
                    {
                        "trial_id": "trial-1",
                        "choice": "left",
                        "response_ms": 800,
                        "free_text": "must not be stored",
                    }
                ],
            }
        )
        self.assertNotIn("email", result)
        self.assertNotIn("free_text", result["responses"][0])
        self.assertEqual(result["cohort"], "novice")

    def test_attention_answers_are_scored_server_side(self) -> None:
        result = study_server.validate_payload(
            {
                "session_id": "session_1234",
                "responses": [{"trial_id": "trial-1", "choice": "left"}],
                "quality_checks": [
                    {
                        "check_id": "attention-01",
                        "choice": "right",
                        "expected_choice": "left",
                        "passed": False,
                    }
                ],
            }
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


if __name__ == "__main__":
    unittest.main()
