import unittest

from procbench import DirectlyFollowsMiner, Event, EventLog, Trace


def trace(*activities: str) -> Trace:
    return Trace(Event(activity) for activity in activities)


class DirectlyFollowsMinerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.miner = DirectlyFollowsMiner()

    def test_counts_start_activities(self) -> None:
        log = EventLog([trace("a", "b"), trace("a", "c"), trace("b")])

        model = self.miner.discover(log)

        self.assertEqual(model.start_counts, {"a": 2, "b": 1})

    def test_counts_end_activities(self) -> None:
        log = EventLog([trace("a", "b"), trace("a", "c"), trace("b")])

        model = self.miner.discover(log)

        self.assertEqual(model.end_counts, {"b": 2, "c": 1})

    def test_counts_directly_follows_edges(self) -> None:
        log = EventLog([trace("a", "b", "c"), trace("a", "c")])

        model = self.miner.discover(log)

        self.assertEqual(
            model.edge_counts,
            {("a", "b"): 1, ("b", "c"): 1, ("a", "c"): 1},
        )
        self.assertEqual(model.activities, frozenset({"a", "b", "c"}))

    def test_counts_repeated_edges(self) -> None:
        log = EventLog([trace("a", "b", "a", "b"), trace("a", "b")])

        model = self.miner.discover(log)

        self.assertEqual(model.edge_counts[("a", "b")], 3)
        self.assertEqual(model.edge_counts[("b", "a")], 1)

    def test_empty_traces_contribute_no_counts(self) -> None:
        log = EventLog([Trace(), trace("a"), Trace()])

        model = self.miner.discover(log)

        self.assertEqual(model.activities, frozenset({"a"}))
        self.assertEqual(model.start_counts, {"a": 1})
        self.assertEqual(model.end_counts, {"a": 1})
        self.assertEqual(model.edge_counts, {})

    def test_model_counts_are_immutable(self) -> None:
        model = self.miner.discover(EventLog([trace("a", "b")]))

        with self.assertRaises(TypeError):
            model.edge_counts[("a", "b")] = 2  # type: ignore[index]


if __name__ == "__main__":
    unittest.main()
