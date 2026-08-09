import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from procbench.cli import main


class CLITests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.directory = Path(self.temporary_directory.name)
        self.log_path = self.directory / "log.csv"
        self.log_path.write_text(
            "case_id,activity,timestamp\n"
            "case-1,A,2026-01-01T10:00:00Z\n"
            "case-1,B,2026-01-01T10:02:00Z\n"
            "case-2,A,2026-01-01T11:00:00Z\n"
            "case-2,C,2026-01-01T11:03:00Z\n",
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def run_cli(self, *arguments: str) -> str:
        output = io.StringIO()
        with redirect_stdout(output):
            exit_code = main(arguments)
        self.assertEqual(exit_code, 0)
        return output.getvalue()

    def test_discover_writes_dfg_dot(self) -> None:
        dot_path = self.directory / "model.dot"

        output = self.run_cli(
            "discover",
            str(self.log_path),
            "--algorithm",
            "dfg",
            "--dot",
            str(dot_path),
        )

        self.assertIn("A -> B: 1", output)
        self.assertIn("A -> C: 1", output)
        self.assertIn("digraph directly_follows", dot_path.read_text(encoding="utf-8"))

    def test_variants_prints_frequencies(self) -> None:
        output = self.run_cli("variants", str(self.log_path))

        self.assertIn("Variants: 2", output)
        self.assertIn("1: A -> B", output)
        self.assertIn("1: A -> C", output)

    def test_performance_prints_duration_statistics(self) -> None:
        output = self.run_cli("performance", str(self.log_path))

        self.assertIn("A -> B: count=1", output)
        self.assertIn("mean=0:02:00", output)

    def test_conformance_prints_deviations_and_summary(self) -> None:
        model_path = self.directory / "allowed.csv"
        model_path.write_text("source,target\nA,B\n", encoding="utf-8")

        output = self.run_cli(
            "conformance",
            str(self.log_path),
            "--model",
            str(model_path),
        )

        self.assertIn("Case case-2, transition 0: A -> C not allowed", output)
        self.assertIn("Conforming cases: 1", output)
        self.assertIn("Deviations: 1", output)

    def test_benchmark_prints_trials_without_exact_timing_assumptions(self) -> None:
        output = self.run_cli(
            "benchmark",
            str(self.log_path),
            "--algorithm",
            "dfg",
            "--repetitions",
            "2",
        )

        self.assertIn("Repetitions: 2", output)
        self.assertIn("Trial 1:", output)
        self.assertIn("Trial 2:", output)
        self.assertIn("Mean:", output)
        self.assertIn("Median:", output)


if __name__ == "__main__":
    unittest.main()

