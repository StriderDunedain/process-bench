import unittest

from procbench import DirectlyFollowsModel, directly_follows_to_dot


class DirectlyFollowsDotTests(unittest.TestCase):
    def test_output_is_deterministic(self) -> None:
        model = DirectlyFollowsModel(
            activities=frozenset({"Reject", "Register", "Check", "Approve"}),
            start_counts={"Register": 3},
            end_counts={"Reject": 1, "Approve": 2},
            edge_counts={
                ("Check", "Reject"): 1,
                ("Register", "Check"): 3,
                ("Check", "Approve"): 2,
            },
        )

        dot = directly_follows_to_dot(model)

        self.assertEqual(
            dot,
            "digraph directly_follows {\n"
            "  rankdir=LR;\n"
            '  start [shape=plaintext, label="start"];\n'
            '  end [shape=plaintext, label="end"];\n'
            '  a0 [label="Approve"];\n'
            '  a1 [label="Check"];\n'
            '  a2 [label="Register"];\n'
            '  a3 [label="Reject"];\n'
            '  start -> a2 [label="3"];\n'
            '  a1 -> a0 [label="2"];\n'
            '  a1 -> a3 [label="1"];\n'
            '  a2 -> a1 [label="3"];\n'
            '  a0 -> end [label="2"];\n'
            '  a3 -> end [label="1"];\n'
            "}\n",
        )

    def test_edge_labels_show_frequency_counts(self) -> None:
        model = DirectlyFollowsModel(
            activities=frozenset({"A", "B"}),
            start_counts={"A": 4},
            end_counts={"B": 4},
            edge_counts={("A", "B"): 4},
        )

        dot = directly_follows_to_dot(model)

        self.assertIn('start -> a0 [label="4"]', dot)
        self.assertIn('a0 -> a1 [label="4"]', dot)
        self.assertIn('a1 -> end [label="4"]', dot)

    def test_activity_labels_are_dot_escaped(self) -> None:
        model = DirectlyFollowsModel(
            activities=frozenset({'Review "request"'}),
            start_counts={'Review "request"': 1},
            end_counts={'Review "request"': 1},
            edge_counts={},
        )

        dot = directly_follows_to_dot(model)

        self.assertIn('label="Review \\"request\\""', dot)


if __name__ == "__main__":
    unittest.main()

