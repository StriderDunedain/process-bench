import unittest
from dataclasses import FrozenInstanceError
from datetime import UTC, datetime, timedelta

from procbench import (
    EdgePerformance,
    Event,
    EventLog,
    PerformanceAnalysisError,
    Trace,
    analyze_performance,
)

BASE_TIME = datetime(2026, 1, 1, tzinfo=UTC)


def event(activity: str, minute: int) -> Event:
    return Event(activity, {"timestamp": BASE_TIME + timedelta(minutes=minute)})


class PerformanceAnalysisTests(unittest.TestCase):
    def test_aggregates_repeated_edges_across_multiple_traces(self) -> None:
        log = EventLog(
            [
                Trace([event("A", 0), event("B", 2), event("A", 3), event("B", 9)]),
                Trace([event("A", 0), event("B", 4)]),
            ]
        )

        performance = analyze_performance(log)

        self.assertEqual(
            performance[("A", "B")],
            EdgePerformance(
                count=3,
                total_duration=timedelta(minutes=12),
                mean_duration=timedelta(minutes=4),
                median_duration=timedelta(minutes=4),
                min_duration=timedelta(minutes=2),
                max_duration=timedelta(minutes=6),
            ),
        )
        self.assertEqual(performance[("B", "A")].count, 1)

    def test_ignores_empty_and_single_event_traces(self) -> None:
        log = EventLog([Trace(), Trace([Event("A")])])

        self.assertEqual(analyze_performance(log), {})

    def test_rejects_missing_or_non_datetime_timestamps(self) -> None:
        invalid_events = [Event("A"), Event("A", {"timestamp": "2026-01-01"})]

        for invalid_event in invalid_events:
            with self.subTest(attributes=invalid_event.attributes):
                log = EventLog([Trace([invalid_event, event("B", 1)])])
                with self.assertRaisesRegex(
                    PerformanceAnalysisError,
                    "trace 0, event 0 requires a datetime 'timestamp' attribute",
                ):
                    analyze_performance(log)

    def test_results_are_immutable(self) -> None:
        performance = analyze_performance(
            EventLog([Trace([event("A", 0), event("B", 1)])])
        )

        with self.assertRaises(TypeError):
            performance[("A", "B")] = performance[("A", "B")]  # type: ignore[index]
        with self.assertRaises(FrozenInstanceError):
            performance[("A", "B")].count = 2  # type: ignore[misc]



if __name__ == "__main__":
    unittest.main()
