"""Duration analysis for adjacent events in event logs."""

from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta
from types import MappingProxyType

from procbench.event_log import Event, EventLog

PerformanceEdge = tuple[str, str]


class PerformanceAnalysisError(ValueError):
    """Raised when event data cannot be used for duration analysis."""


@dataclass(frozen=True, slots=True)
class EdgePerformance:
    """Duration statistics for one directly adjacent activity pair."""

    count: int
    total_duration: timedelta
    mean_duration: timedelta
    median_duration: timedelta
    min_duration: timedelta
    max_duration: timedelta


def analyze_performance(
    log: EventLog,
) -> Mapping[PerformanceEdge, EdgePerformance]:
    """Aggregate durations between directly adjacent events by activity pair."""

    durations_by_edge: dict[PerformanceEdge, list[timedelta]] = defaultdict(list)

    for trace_index, trace in enumerate(log):
        if len(trace) < 2:
            continue

        timestamps = tuple(
            _timestamp(event, trace_index, event_index)
            for event_index, event in enumerate(trace)
        )
        for event_index, (source, target) in enumerate(zip(trace, trace[1:])):
            try:
                duration = timestamps[event_index + 1] - timestamps[event_index]
            except TypeError as error:
                raise PerformanceAnalysisError(
                    f"trace {trace_index}, events {event_index} and "
                    f"{event_index + 1} have incompatible timestamps"
                ) from error
            durations_by_edge[(source.activity, target.activity)].append(duration)

    results = {
        edge: _summarize(durations)
        for edge, durations in durations_by_edge.items()
    }
    return MappingProxyType(results)


def _timestamp(event: Event, trace_index: int, event_index: int) -> datetime:
    timestamp = event.attributes.get("timestamp")
    if not isinstance(timestamp, datetime):
        raise PerformanceAnalysisError(
            f"trace {trace_index}, event {event_index} requires a datetime "
            "'timestamp' attribute"
        )
    return timestamp


def _summarize(durations: list[timedelta]) -> EdgePerformance:
    ordered = sorted(durations)
    count = len(ordered)
    middle = count // 2
    if count % 2:
        median_duration = ordered[middle]
    else:
        median_duration = (ordered[middle - 1] + ordered[middle]) / 2

    total_duration = sum(ordered, timedelta())
    return EdgePerformance(
        count=count,
        total_duration=total_duration,
        mean_duration=total_duration / count,
        median_duration=median_duration,
        min_duration=ordered[0],
        max_duration=ordered[-1],
    )

