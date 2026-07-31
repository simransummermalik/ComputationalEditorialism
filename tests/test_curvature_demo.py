from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "run_curvature_demo.py"


class CurvatureDemoTests(unittest.TestCase):
    def run_demo(self, output: Path, *arguments: str) -> tuple[dict, dict]:
        completed = subprocess.run(
            [
                sys.executable,
                "-S",
                str(SCRIPT),
                "--output",
                str(output),
                *arguments,
            ],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
        return json.loads(completed.stdout), json.loads(
            output.read_text(encoding="utf-8")
        )

    def test_executable_demo_distinguishes_exact_and_curved_fields(self) -> None:
        self.assertTrue(os.access(SCRIPT, os.X_OK))
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "nested" / "curvature.json"
            summary, report = self.run_demo(
                output,
                "--seed",
                "41",
                "--perturbation",
                "0.375",
                "--tolerance",
                "1e-12",
            )

        self.assertEqual(report["schema_version"], "1.0")
        self.assertEqual(report["api_module"], "judgment_geometry.complex")
        self.assertEqual(report["complex"]["vertex_count"], 4)
        self.assertEqual(report["complex"]["edge_count"], 4)
        self.assertEqual(report["complex"]["face_count"], 1)

        integrable = report["integrable"]
        self.assertLessEqual(integrable["max_abs_circulation"], 1e-12)
        self.assertFalse(integrable["nonintegrability_detected"])
        self.assertTrue(integrable["potential_fit"]["exact"])
        self.assertGreater(
            abs(integrable["scalar_utility_mixed_difference"]), 1e-12
        )
        self.assertTrue(
            report["checks"]["interaction_coexists_with_zero_circulation"]
        )
        self.assertLessEqual(
            integrable["potential_fit"]["residual_energy"], 1e-24
        )

        nonintegrable = report["nonintegrable"]
        self.assertAlmostEqual(
            nonintegrable["max_abs_circulation"], 0.375, places=12
        )
        self.assertTrue(nonintegrable["nonintegrability_detected"])
        self.assertFalse(nonintegrable["potential_fit"]["exact"])
        self.assertGreater(
            nonintegrable["potential_fit"]["residual_energy"], 0.0
        )
        self.assertGreater(
            nonintegrable["potential_fit"]["residual_fraction"], 0.0
        )
        self.assertTrue(report["checks"]["all_passed"])
        self.assertTrue(summary["checks"]["all_passed"])

    def test_report_is_deterministic(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            first_path = Path(directory) / "first.json"
            second_path = Path(directory) / "second.json"
            _, first = self.run_demo(first_path, "--seed", "919")
            _, second = self.run_demo(second_path, "--seed", "919")
        self.assertEqual(first, second)

    def test_cli_rejects_a_degenerate_square(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "unused.json"
            completed = subprocess.run(
                [
                    sys.executable,
                    "-S",
                    str(SCRIPT),
                    "--output",
                    str(output),
                    "--x-variable",
                    "margin",
                    "--y-variable",
                    "margin",
                ],
                cwd=ROOT,
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(completed.returncode, 2)
            self.assertIn("must be distinct", completed.stderr)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
