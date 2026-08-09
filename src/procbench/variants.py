"""Activity-sequence variant analysis."""

from collections import Counter
from collections.abc import Mapping
from types import MappingProxyType

from procbench.event_log import EventLog

Variant = tuple[str, ...]


def variant_frequencies(log: EventLog) -> Mapping[Variant, int]:
    """Count traces grouped by their ordered activity sequence."""

    counts = Counter(tuple(event.activity for event in trace) for trace in log)
    return MappingProxyType(dict(counts))

