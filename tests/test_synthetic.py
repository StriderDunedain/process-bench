import unittest
from datetime import UTC, datetime

from procbench import generate_synthetic_log


class SyntheticLogTests(unittest.TestCase):
    def test_generation_is_deterministic_for_a_seed(self) -> None:
        variants = {("register", "approve"), ("register", "reject")}

        first = generate_synthetic_log(variants, 20, seed=42)
        second = generate_synthetic_log(variants, 20, seed=42)

        self.assertEqual(first, second)

    def test_generates_configured_number_of_cases(self) -> None:
        log = generate_synthetic_log([("a",)], 7, seed=1)

        self.assertEqual(len(log), 7)
        self.assertEqual(
            [trace.attributes["case_id"] for trace in log],
            [str(index) for index in range(7)],
        )

    def test_uses_only_configured_process_variants(self) -> None:
        variants = {("a", "b"), ("a", "c", "b")}

        log = generate_synthetic_log(variants, 20, seed=7)

        generated = {
            tuple(event.activity for event in trace) for trace in log
        }
        self.assertLessEqual(generated, variants)

    def test_events_include_timestamps(self) -> None:
        start = datetime(2026, 1, 1, 9, 0, tzinfo=UTC)

        log = generate_synthetic_log([("a", "b")], 1, seed=1, start_time=start)

        self.assertEqual(log[0][0].attributes["timestamp"], start)
        self.assertEqual(
            log[0][1].attributes["timestamp"],
            datetime(2026, 1, 1, 9, 1, tzinfo=UTC),
        )

    def test_zero_cases_allows_no_configured_variants(self) -> None:
        self.assertEqual(len(generate_synthetic_log([], 0, seed=1)), 0)


if __name__ == "__main__":
    unittest.main()
