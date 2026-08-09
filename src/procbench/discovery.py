"""Common interface for process discovery algorithms."""

from typing import Protocol, TypeVar

from procbench.event_log import EventLog

ModelT_co = TypeVar("ModelT_co", covariant=True)


class DiscoveryAlgorithm(Protocol[ModelT_co]):
    """An algorithm that discovers a model from an event log."""

    def discover(self, log: EventLog) -> ModelT_co: ...

