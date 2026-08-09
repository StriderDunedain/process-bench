import unittest
from dataclasses import FrozenInstanceError

from procbench import AlphaMiner, AlphaPlace, Event, EventLog, Trace


def trace(*activities: str) -> Trace:
    return Trace(Event(activity) for activity in activities)


class AlphaMinerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.miner = AlphaMiner()

    def test_simple_sequence(self) -> None:
        model = self.miner.discover(EventLog([trace("A", "B", "C")]))

        self.assertEqual(model.activities, frozenset({"A", "B", "C"}))
        self.assertEqual(model.start_activities, frozenset({"A"}))
        self.assertEqual(model.end_activities, frozenset({"C"}))
        self.assertEqual(
            model.directly_follows,
            frozenset({("A", "B"), ("B", "C")}),
        )
        self.assertEqual(
            model.causality,
            frozenset({("A", "B"), ("B", "C")}),
        )
        self.assertIn(("A", "C"), model.no_relation)
        self.assertIn(("C", "A"), model.no_relation)
        self.assertEqual(model.parallelism, frozenset())
        self.assertEqual(
            model.places,
            frozenset(
                {
                    AlphaPlace({"A"}, {"B"}),
                    AlphaPlace({"B"}, {"C"}),
                }
            ),
        )

    def test_exclusive_branching_has_no_relation_between_branches(self) -> None:
        log = EventLog(
            [trace("A", "B", "D"), trace("A", "C", "D")]
        )

        model = self.miner.discover(log)

        self.assertEqual(
            model.causality,
            frozenset(
                {("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")}
            ),
        )
        self.assertIn(("B", "C"), model.no_relation)
        self.assertIn(("C", "B"), model.no_relation)
        self.assertNotIn(("B", "C"), model.parallelism)
        self.assertEqual(
            model.places,
            frozenset(
                {
                    AlphaPlace({"A"}, {"B", "C"}),
                    AlphaPlace({"B", "C"}, {"D"}),
                }
            ),
        )

    def test_bidirectional_directly_follows_indicates_parallelism(self) -> None:
        log = EventLog(
            [trace("A", "B", "C", "D"), trace("A", "C", "B", "D")]
        )

        model = self.miner.discover(log)

        self.assertEqual(
            model.parallelism,
            frozenset({("B", "C"), ("C", "B")}),
        )
        self.assertIn(("A", "B"), model.causality)
        self.assertIn(("A", "C"), model.causality)
        self.assertIn(("B", "D"), model.causality)
        self.assertIn(("C", "D"), model.causality)
        self.assertEqual(
            model.places,
            frozenset(
                {
                    AlphaPlace({"A"}, {"B"}),
                    AlphaPlace({"A"}, {"C"}),
                    AlphaPlace({"B"}, {"D"}),
                    AlphaPlace({"C"}, {"D"}),
                }
            ),
        )

    def test_empty_log_returns_empty_model(self) -> None:
        model = self.miner.discover(EventLog())

        self.assertEqual(model.activities, frozenset())
        self.assertEqual(model.start_activities, frozenset())
        self.assertEqual(model.end_activities, frozenset())
        self.assertEqual(model.directly_follows, frozenset())
        self.assertEqual(model.causality, frozenset())
        self.assertEqual(model.parallelism, frozenset())
        self.assertEqual(model.no_relation, frozenset())
        self.assertEqual(model.places, frozenset())

    def test_model_is_immutable(self) -> None:
        model = self.miner.discover(EventLog([trace("A", "B")]))

        with self.assertRaises(FrozenInstanceError):
            model.activities = frozenset()  # type: ignore[misc]


if __name__ == "__main__":
    unittest.main()
