from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from judgment_geometry.benchmark import (
    SyntheticBenchmarkConfig,
    run_synthetic_benchmark,
)


class BenchmarkTests(unittest.TestCase):
    def test_small_end_to_end_benchmark(self) -> None:
        config = SyntheticBenchmarkConfig(
            layout_count=6,
            evaluator_count=4,
            comparisons_per_evaluator=24,
            repetitions=2,
            seed=7,
        )
        dataset, report = run_synthetic_benchmark(config)
        self.assertEqual(len(dataset.observations), 192)
        self.assertEqual(
            set(report["splits"]),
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
        self.assertIn("k_shot_adaptation", report["splits"]["evaluator"])
        self.assertGreater(
            report["splits"]["compound"]["specification"]["test_size"], 0
        )
        for split in report["splits"].values():
            self.assertIn("pooled_bradley_terry", split)
            self.assertIn("evaluator_conditioned_bradley_terry", split)

    def test_generate_trials_cli_writes_valid_jsonl(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "trials.jsonl"
            completed = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "generate_trials.py"),
                    "--output",
                    str(output),
                    "--layouts",
                    "4",
                    "--evaluators",
                    "4",
                    "--comparisons-per-evaluator",
                    "12",
                    "--repetitions",
                    "1",
                    "--seed",
                    "502",
                ],
                cwd=ROOT,
                check=True,
                capture_output=True,
                text=True,
            )
            summary = json.loads(completed.stdout)
            self.assertEqual(summary["records"], 48)
            lines = output.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 48)
            self.assertEqual(json.loads(lines[0])["schema_version"], "1.0")

    def test_generate_trials_cli_accepts_makefile_total_alias(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "trials.json"
            subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "generate_trials.py"),
                    "--output",
                    str(output),
                    "--trials",
                    "17",
                    "--seed",
                    "504",
                ],
                cwd=ROOT,
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertEqual(len(output.read_text().splitlines()), 17)

    def test_synthetic_cli_writes_report_and_optional_records(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            report_path = Path(directory) / "report.json"
            observations_path = Path(directory) / "observations.jsonl"
            completed = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "run_synthetic_benchmark.py"),
                    "--report",
                    str(report_path),
                    "--observations",
                    str(observations_path),
                    "--layouts",
                    "4",
                    "--evaluators",
                    "4",
                    "--comparisons-per-evaluator",
                    "24",
                    "--repetitions",
                    "1",
                    "--seed",
                    "503",
                ],
                cwd=ROOT,
                check=True,
                capture_output=True,
                text=True,
            )
            summary = json.loads(completed.stdout)
            report = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertEqual(summary["observations"], 96)
            self.assertEqual(len(observations_path.read_text().splitlines()), 96)
            self.assertEqual(len(report["splits"]), 7)


if __name__ == "__main__":
    unittest.main()
