import unittest
from dataclasses import FrozenInstanceError

from procbench import (
    Event,
    EventLog,
    Trace,
    TransitionDeviation,
    check_transition_conformance,
)


def trace(case_id: str, *activities: str) -> Trace:
    return Trace(
        (Event(activity) for activity in activities),
        {"case_id": case_id},
    )


class TransitionConformanceTests(unittest.TestCase):
    def test_reports_disallowed_transitions_per_case(self) -> None:
        log = EventLog(
            [
                trace("conforming", "A", "B", "C"),
                trace("deviating", "A", "C", "B"),
            ]
        )

        report = check_transition_conformance(log, {("A", "B"), ("B", "C")})

        self.assertTrue(report.cases[0].conforms)
        self.assertEqual(report.cases[1].case_id, "deviating")
        self.assertEqual(
            report.cases[1].deviations,
            (
                TransitionDeviation(0, "A", "C"),
                TransitionDeviation(1, "C", "B"),
            ),
        )

    def test_reports_aggregate_counts(self) -> None:
        log = EventLog(
            [
                trace("one", "A", "B", "C"),
                trace("two", "A", "C", "B"),
                trace("empty"),
                trace("single", "A"),
            ]
        )

        report = check_transition_conformance(log, {("A", "B"), ("B", "C")})

        self.assertEqual(report.case_count, 4)
        self.assertEqual(report.conforming_case_count, 3)
        self.assertEqual(report.transition_count, 4)
        self.assertEqual(report.deviation_count, 2)

    def test_repeated_disallowed_transitions_are_reported_separately(self) -> None:
        report = check_transition_conformance(
            EventLog([trace("case", "A", "B", "A", "B")]),
            {("B", "A")},
        )

        self.assertEqual(
            report.cases[0].deviations,
            (
                TransitionDeviation(0, "A", "B"),
                TransitionDeviation(2, "A", "B"),
            ),
        )
        self.assertEqual(report.deviation_count, 2)

    def test_results_are_immutable(self) -> None:
        report = check_transition_conformance(EventLog([trace("case", "A")]), set())

        with self.assertRaises(FrozenInstanceError):
            report.deviation_count = 1  # type: ignore[misc]
        with self.assertRaises(FrozenInstanceError):
            report.cases[0].case_id = "changed"  # type: ignore[misc]


if __name__ == "__main__":
    unittest.main()

