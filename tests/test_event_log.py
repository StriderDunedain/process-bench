import unittest
from dataclasses import FrozenInstanceError
from datetime import datetime, timezone

from procbench import Event, EventLog, Trace


class EventTests(unittest.TestCase):
    def test_event_stores_activity_and_attributes(self) -> None:
        event = Event("approve", {"resource": "alice", "cost": 3.5})

        self.assertEqual(event.activity, "approve")
        self.assertEqual(event.attributes, {"resource": "alice", "cost": 3.5})

    def test_event_accepts_datetime_attribute(self) -> None:
        timestamp = datetime(2026, 8, 9, 12, 30, tzinfo=timezone.utc)

        event = Event("approve", {"timestamp": timestamp})

        self.assertEqual(event.attributes["timestamp"], timestamp)

    def test_event_is_immutable_and_copies_attributes(self) -> None:
        attributes = {"resource": "alice"}
        event = Event("approve", attributes)
        attributes["resource"] = "bob"

        self.assertEqual(event.attributes["resource"], "alice")
        with self.assertRaises(TypeError):
            event.attributes["resource"] = "bob"  # type: ignore[index]
        with self.assertRaises(FrozenInstanceError):
            event.activity = "reject"  # type: ignore[misc]

    def test_event_validates_its_data(self) -> None:
        with self.assertRaises(ValueError):
            Event("")
        with self.assertRaises(TypeError):
            Event("approve", {"nested": []})  # type: ignore[dict-item]


class TraceTests(unittest.TestCase):
    def test_trace_is_an_ordered_sequence(self) -> None:
        events = [Event("start"), Event("finish")]
        trace = Trace(events, {"case_id": "42"})

        self.assertEqual(len(trace), 2)
        self.assertEqual(list(trace), events)
        self.assertEqual(trace[0].activity, "start")
        self.assertEqual(trace[:1], (events[0],))
        self.assertEqual(trace.attributes["case_id"], "42")

    def test_trace_copies_input_collection(self) -> None:
        events = [Event("start")]
        trace = Trace(events)
        events.append(Event("finish"))

        self.assertEqual(len(trace), 1)
        with self.assertRaises(FrozenInstanceError):
            trace.events = ()  # type: ignore[misc]

    def test_trace_rejects_non_events(self) -> None:
        with self.assertRaises(TypeError):
            Trace(["start"])  # type: ignore[list-item]


class EventLogTests(unittest.TestCase):
    def test_log_is_an_ordered_sequence(self) -> None:
        traces = [Trace([Event("a")]), Trace([Event("b")])]
        log = EventLog(traces, {"source": "synthetic"})

        self.assertEqual(len(log), 2)
        self.assertEqual(list(log), traces)
        self.assertEqual(log[1][0].activity, "b")
        self.assertEqual(log[:1], (traces[0],))
        self.assertEqual(log.attributes["source"], "synthetic")

    def test_log_copies_input_collection(self) -> None:
        traces = [Trace([Event("a")])]
        log = EventLog(traces)
        traces.clear()

        self.assertEqual(len(log), 1)
        with self.assertRaises(FrozenInstanceError):
            log.traces = ()  # type: ignore[misc]

    def test_log_rejects_non_traces(self) -> None:
        with self.assertRaises(TypeError):
            EventLog([Event("a")])  # type: ignore[list-item]


if __name__ == "__main__":
    unittest.main()
