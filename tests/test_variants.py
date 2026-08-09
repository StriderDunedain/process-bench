import unittest

from procbench import Event, EventLog, Trace, variant_frequencies


def trace(*activities: str) -> Trace:
    return Trace(Event(activity) for activity in activities)


class VariantFrequencyTests(unittest.TestCase):
    def test_groups_traces_by_activity_sequence(self) -> None:
        log = EventLog(
            [trace("a", "b"), trace("a", "c"), trace("a", "b")]
        )

        frequencies = variant_frequencies(log)

        self.assertEqual(frequencies, {("a", "b"): 2, ("a", "c"): 1})

    def test_empty_traces_form_empty_variant(self) -> None:
        log = EventLog([Trace(), trace("a"), Trace()])

        frequencies = variant_frequencies(log)

        self.assertEqual(frequencies, {(): 2, ("a",): 1})

    def test_frequency_data_is_immutable(self) -> None:
        frequencies = variant_frequencies(EventLog([trace("a")]))

        with self.assertRaises(TypeError):
            frequencies[("a",)] = 2  # type: ignore[index]


if __name__ == "__main__":
    unittest.main()

