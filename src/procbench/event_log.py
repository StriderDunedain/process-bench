"""Immutable in-memory representations of process-mining event logs."""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime
from types import MappingProxyType
from typing import overload

AttributeValue = str | int | float | bool | datetime | None
Attributes = Mapping[str, AttributeValue]


def _freeze_attributes(attributes: Attributes | None) -> Attributes:
    if attributes is None:
        return MappingProxyType({})

    copied = dict(attributes)
    if not all(isinstance(key, str) for key in copied):
        raise TypeError("attribute names must be strings")
    if not all(
        value is None or isinstance(value, (str, int, float, bool, datetime))
        for value in copied.values()
    ):
        raise TypeError("attribute values must be immutable scalar values")
    return MappingProxyType(copied)


@dataclass(frozen=True, slots=True, init=False)
class Event:
    """A named process activity and its immutable attributes."""

    activity: str
    attributes: Attributes = field(compare=True)

    def __init__(self, activity: str, attributes: Attributes | None = None) -> None:
        if not isinstance(activity, str):
            raise TypeError("activity must be a string")
        if not activity:
            raise ValueError("activity must not be empty")
        object.__setattr__(self, "activity", activity)
        object.__setattr__(self, "attributes", _freeze_attributes(attributes))


@dataclass(frozen=True, slots=True, init=False)
class Trace(Sequence[Event]):
    """An immutable, ordered sequence of events for one process instance."""

    events: tuple[Event, ...]
    attributes: Attributes = field(compare=True)

    def __init__(
        self,
        events: Iterable[Event] = (),
        attributes: Attributes | None = None,
    ) -> None:
        copied_events = tuple(events)
        if not all(isinstance(event, Event) for event in copied_events):
            raise TypeError("a trace can contain only Event instances")
        object.__setattr__(self, "events", copied_events)
        object.__setattr__(self, "attributes", _freeze_attributes(attributes))

    @overload
    def __getitem__(self, index: int) -> Event: ...

    @overload
    def __getitem__(self, index: slice) -> tuple[Event, ...]: ...

    def __getitem__(self, index: int | slice) -> Event | tuple[Event, ...]:
        return self.events[index]

    def __len__(self) -> int:
        return len(self.events)

    def __iter__(self) -> Iterator[Event]:
        return iter(self.events)


@dataclass(frozen=True, slots=True, init=False)
class EventLog(Sequence[Trace]):
    """An immutable, ordered collection of process traces."""

    traces: tuple[Trace, ...]
    attributes: Attributes = field(compare=True)

    def __init__(
        self,
        traces: Iterable[Trace] = (),
        attributes: Attributes | None = None,
    ) -> None:
        copied_traces = tuple(traces)
        if not all(isinstance(trace, Trace) for trace in copied_traces):
            raise TypeError("an event log can contain only Trace instances")
        object.__setattr__(self, "traces", copied_traces)
        object.__setattr__(self, "attributes", _freeze_attributes(attributes))

    @overload
    def __getitem__(self, index: int) -> Trace: ...

    @overload
    def __getitem__(self, index: slice) -> tuple[Trace, ...]: ...

    def __getitem__(self, index: int | slice) -> Trace | tuple[Trace, ...]:
        return self.traces[index]

    def __len__(self) -> int:
        return len(self.traces)

    def __iter__(self) -> Iterator[Trace]:
        return iter(self.traces)
