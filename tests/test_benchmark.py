import unittest
from dataclasses import FrozenInstanceError
from unittest.mock import patch

from procbench import BenchmarkResult, Event, EventLog, Trace, benchmark


class RecordingAlgorithm:
    def __init__(self) -> None:
        self.logs: list[EventLog] = []

    def discover(self, log: EventLog) -> str:
        self.logs.append(log)
        return "model representation is irrelevant"


class BenchmarkTests(unittest.TestCase):
    def setUp(self) -> None:
        self.log = EventLog(
            [
                Trace([Event("a"), Event("b")]),
                Trace([Event("a")]),
            ]
        )

    @patch(
        "procbench.benchmark.perf_counter",
        side_effect=[1.0, 1.1, 2.0, 2.3, 3.0, 3.2],
    )
    def test_returns_all_trial_results(self, _perf_counter: object) -> None:
        algorithm = RecordingAlgorithm()

        report = benchmark(algorithm, self.log, repetitions=3)

        self.assertEqual(len(report.results), 3)
        self.assertEqual(algorithm.logs, [self.log, self.log, self.log])
        for result in report.results:
            self.assertEqual(result.algorithm_name, "RecordingAlgorithm")
            self.assertEqual(result.case_count, 2)
            self.assertEqual(result.event_count, 3)
            self.assertGreaterEqual(result.runtime_seconds, 0.0)

    @patch(
        "procbench.benchmark.perf_counter",
        side_effect=[1.0, 1.1, 2.0, 2.4, 3.0, 3.2],
    )
    def test_provides_mean_and_median_runtime(
        self, _perf_counter: object
    ) -> None:
        report = benchmark(RecordingAlgorithm(), self.log, repetitions=3)

        self.assertAlmostEqual(report.mean_runtime_seconds, (0.1 + 0.4 + 0.2) / 3)
        self.assertAlmostEqual(report.median_runtime_seconds, 0.2)

    def test_result_is_immutable(self) -> None:
        result = BenchmarkResult("algorithm", 1, 2, 0.1)

        with self.assertRaises(FrozenInstanceError):
            result.runtime_seconds = 0.2  # type: ignore[misc]

    def test_repetitions_must_be_positive(self) -> None:
        with self.assertRaises(ValueError):
            benchmark(RecordingAlgorithm(), self.log, repetitions=0)


if __name__ == "__main__":
    unittest.main()

