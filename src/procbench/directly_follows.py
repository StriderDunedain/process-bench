"""Directly-follows process discovery."""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from procbench.event_log import EventLog

Edge = tuple[str, str]


@dataclass(frozen=True, slots=True, init=False)
class DirectlyFollowsModel:
    """Immutable activity and frequency counts discovered from an event log."""

    activities: frozenset[str]
    start_counts: Mapping[str, int]
    end_counts: Mapping[str, int]
    edge_counts: Mapping[Edge, int]

    def __init__(
        self,
        activities: frozenset[str],
        start_counts: Mapping[str, int],
        end_counts: Mapping[str, int],
        edge_counts: Mapping[Edge, int],
    ) -> None:
        object.__setattr__(self, "activities", frozenset(activities))
        object.__setattr__(self, "start_counts", MappingProxyType(dict(start_counts)))
        object.__setattr__(self, "end_counts", MappingProxyType(dict(end_counts)))
        object.__setattr__(self, "edge_counts", MappingProxyType(dict(edge_counts)))


@dataclass(frozen=True, slots=True)
class DirectlyFollowsMiner:
    """Discover directly-follows frequencies from adjacent trace events."""

    def discover(self, log: EventLog) -> DirectlyFollowsModel:
        activities: set[str] = set()
        start_counts: Counter[str] = Counter()
        end_counts: Counter[str] = Counter()
        edge_counts: Counter[Edge] = Counter()

        for trace in log:
            activities.update(event.activity for event in trace)
            if not trace:
                continue

            start_counts[trace[0].activity] += 1
            end_counts[trace[-1].activity] += 1
            edge_counts.update(
                (left.activity, right.activity)
                for left, right in zip(trace, trace[1:])
            )

        return DirectlyFollowsModel(
            activities=frozenset(activities),
            start_counts=start_counts,
            end_counts=end_counts,
            edge_counts=edge_counts,
        )

