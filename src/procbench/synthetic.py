"""Small deterministic synthetic event-log generator."""

from collections.abc import Iterable
from datetime import UTC, datetime, timedelta
from random import Random

from procbench.event_log import Event, EventLog, Trace

DEFAULT_START_TIME = datetime(2020, 1, 1, tzinfo=UTC)


def generate_synthetic_log(
    variants: Iterable[Iterable[str]],
    case_count: int,
    *,
    seed: int | None = None,
    start_time: datetime = DEFAULT_START_TIME,
) -> EventLog:
    """Generate cases by uniformly sampling configured activity sequences."""

    if case_count < 0:
        raise ValueError("case_count must not be negative")

    configured_variants = tuple(sorted(tuple(variant) for variant in variants))
    if case_count and not configured_variants:
        raise ValueError("at least one variant is required to generate cases")

    random = Random(seed)
    traces: list[Trace] = []
    for case_index in range(case_count):
        activities = random.choice(configured_variants)
        case_start = start_time + timedelta(days=case_index)
        events = (
            Event(
                activity,
                {"timestamp": case_start + timedelta(minutes=event_index)},
            )
            for event_index, activity in enumerate(activities)
        )
        traces.append(Trace(events, {"case_id": str(case_index)}))

    return EventLog(traces, {"generator": "synthetic"})
