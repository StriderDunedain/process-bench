import tempfile
import unittest
from datetime import UTC, datetime
from pathlib import Path

from procbench import CSVLogError, EventLog, load_csv_event_log


class CSVLoaderTests(unittest.TestCase):
    def load(self, content: str) -> EventLog:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "log.csv"
            path.write_text(content, encoding="utf-8")
            return load_csv_event_log(path)

    def test_groups_cases_and_sorts_events_by_timestamp(self) -> None:
        log = self.load(
            "case_id,activity,timestamp\n"
            "case-1,Finish,2026-01-01T10:05:00+00:00\n"
            "case-2,Register,2026-01-02T09:00:00+00:00\n"
            "case-1,Register,2026-01-01T10:00:00+00:00\n"
        )

        self.assertEqual(len(log), 2)
        self.assertEqual(log[0].attributes["case_id"], "case-1")
        self.assertEqual([event.activity for event in log[0]], ["Register", "Finish"])

    def test_parses_timestamps_and_preserves_additional_columns(self) -> None:
        log = self.load(
            "case_id,activity,timestamp,resource,cost\n"
            "case-1,Check,2026-01-01T10:00:00Z,alice,12.50\n"
        )

        event = log[0][0]
        self.assertEqual(
            event.attributes["timestamp"],
            datetime(2026, 1, 1, 10, 0, tzinfo=UTC),
        )
        self.assertEqual(event.attributes["resource"], "alice")
        self.assertEqual(event.attributes["cost"], "12.50")

    def test_rejects_missing_required_columns(self) -> None:
        with self.assertRaisesRegex(CSVLogError, "timestamp"):
            self.load("case_id,activity\ncase-1,Register\n")

    def test_rejects_invalid_timestamp_with_row_number(self) -> None:
        with self.assertRaisesRegex(CSVLogError, "row 2.*invalid timestamp"):
            self.load("case_id,activity,timestamp\ncase-1,Register,not-a-date\n")

    def test_rejects_empty_required_values(self) -> None:
        with self.assertRaisesRegex(CSVLogError, "empty 'activity'"):
            self.load(
                "case_id,activity,timestamp\n"
                "case-1,,2026-01-01T10:00:00\n"
            )

    def test_rejects_mixed_timestamp_awareness_within_case(self) -> None:
        with self.assertRaisesRegex(CSVLogError, "timezone-aware and naive"):
            self.load(
                "case_id,activity,timestamp\n"
                "case-1,A,2026-01-01T10:00:00Z\n"
                "case-1,B,2026-01-01T11:00:00\n"
            )


if __name__ == "__main__":
    unittest.main()
