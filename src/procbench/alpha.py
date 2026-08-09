"""Educational Alpha-style discovery for small, clean event logs.

This intentionally limited miner derives footprint relations and maximal place
candidates. It is not robust to noise, handles short loops weakly, uses an
exponential candidate search, and is not production process discovery.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from itertools import combinations

from procbench.event_log import EventLog

AlphaRelation = tuple[str, str]


@dataclass(frozen=True, slots=True, init=False)
class AlphaPlace:
    """A candidate place connecting input activities to output activities."""

    input_activities: frozenset[str]
    output_activities: frozenset[str]

    def __init__(
        self,
        input_activities: Iterable[str],
        output_activities: Iterable[str],
    ) -> None:
        object.__setattr__(self, "input_activities", frozenset(input_activities))
        object.__setattr__(self, "output_activities", frozenset(output_activities))


@dataclass(frozen=True, slots=True, init=False)
class AlphaModel:
    """Immutable Alpha footprint and its maximal candidate places."""

    activities: frozenset[str]
    start_activities: frozenset[str]
    end_activities: frozenset[str]
    directly_follows: frozenset[AlphaRelation]
    causality: frozenset[AlphaRelation]
    parallelism: frozenset[AlphaRelation]
    no_relation: frozenset[AlphaRelation]
    places: frozenset[AlphaPlace]

    def __init__(
        self,
        activities: Iterable[str],
        start_activities: Iterable[str],
        end_activities: Iterable[str],
        directly_follows: Iterable[AlphaRelation],
        causality: Iterable[AlphaRelation],
        parallelism: Iterable[AlphaRelation],
        no_relation: Iterable[AlphaRelation],
        places: Iterable[AlphaPlace],
    ) -> None:
        object.__setattr__(self, "activities", frozenset(activities))
        object.__setattr__(self, "start_activities", frozenset(start_activities))
        object.__setattr__(self, "end_activities", frozenset(end_activities))
        object.__setattr__(self, "directly_follows", frozenset(directly_follows))
        object.__setattr__(self, "causality", frozenset(causality))
        object.__setattr__(self, "parallelism", frozenset(parallelism))
        object.__setattr__(self, "no_relation", frozenset(no_relation))
        object.__setattr__(self, "places", frozenset(places))


@dataclass(frozen=True, slots=True)
class AlphaMiner:
    """Discover a basic Alpha result from directly adjacent events."""

    def discover(self, log: EventLog) -> AlphaModel:
        activities = frozenset(
            event.activity for trace in log for event in trace
        )
        start_activities = frozenset(trace[0].activity for trace in log if trace)
        end_activities = frozenset(trace[-1].activity for trace in log if trace)
        directly_follows = frozenset(
            (source.activity, target.activity)
            for trace in log
            for source, target in zip(trace, trace[1:])
        )

        distinct_pairs = (
            (source, target)
            for source in activities
            for target in activities
            if source != target
        )
        causality: set[AlphaRelation] = set()
        parallelism: set[AlphaRelation] = set()
        no_relation: set[AlphaRelation] = set()

        for relation in distinct_pairs:
            reverse = (relation[1], relation[0])
            follows = relation in directly_follows
            follows_reverse = reverse in directly_follows
            if follows and not follows_reverse:
                causality.add(relation)
            elif follows and follows_reverse:
                parallelism.add(relation)
            elif not follows and not follows_reverse:
                no_relation.add(relation)

        return AlphaModel(
            activities=activities,
            start_activities=start_activities,
            end_activities=end_activities,
            directly_follows=directly_follows,
            causality=causality,
            parallelism=parallelism,
            no_relation=no_relation,
            places=_maximal_places(activities, causality, no_relation),
        )


def _maximal_places(
    activities: frozenset[str],
    causality: set[AlphaRelation],
    no_relation: set[AlphaRelation],
) -> frozenset[AlphaPlace]:
    subsets = tuple(_nonempty_subsets(activities))
    candidates = {
        AlphaPlace(inputs, outputs)
        for inputs in subsets
        for outputs in subsets
        if _pairwise_unrelated(inputs, no_relation)
        and _pairwise_unrelated(outputs, no_relation)
        and all((source, target) in causality for source in inputs for target in outputs)
    }
    return frozenset(
        candidate
        for candidate in candidates
        if not any(
            candidate != other
            and candidate.input_activities <= other.input_activities
            and candidate.output_activities <= other.output_activities
            for other in candidates
        )
    )


def _nonempty_subsets(activities: frozenset[str]) -> Iterable[frozenset[str]]:
    ordered = sorted(activities)
    for size in range(1, len(ordered) + 1):
        for subset in combinations(ordered, size):
            yield frozenset(subset)


def _pairwise_unrelated(
    activities: frozenset[str],
    no_relation: set[AlphaRelation],
) -> bool:
    return all(pair in no_relation for pair in combinations(sorted(activities), 2))
