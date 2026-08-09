"""Lightweight transition-based conformance checking."""

from collections.abc import Iterable
from dataclasses import dataclass

from procbench.event_log import EventLog, Trace

Transition = tuple[str, str]


@dataclass(frozen=True, slots=True)
class TransitionDeviation:
    """One directly adjacent transition absent from the reference model."""

    position: int
    source: str
    target: str


@dataclass(frozen=True, slots=True)
class CaseConformanceResult:
    """Transition deviations found in one trace."""

    case_id: str
    transition_count: int
    deviations: tuple[TransitionDeviation, ...]

    @property
    def conforms(self) -> bool:
        return not self.deviations


@dataclass(frozen=True, slots=True)
class ConformanceReport:
    """Per-case deviations and aggregate transition conformance counts."""

    cases: tuple[CaseConformanceResult, ...]
    case_count: int
    conforming_case_count: int
    transition_count: int
    deviation_count: int


def check_transition_conformance(
    log: EventLog,
    allowed_transitions: Iterable[Transition],
) -> ConformanceReport:
    """Check traces against allowed adjacent transitions without alignments."""

    allowed = frozenset(allowed_transitions)
    cases: list[CaseConformanceResult] = []

    for trace_index, trace in enumerate(log):
        deviations = tuple(
            TransitionDeviation(position, source.activity, target.activity)
            for position, (source, target) in enumerate(zip(trace, trace[1:]))
            if (source.activity, target.activity) not in allowed
        )
        cases.append(
            CaseConformanceResult(
                case_id=_case_id(trace, trace_index),
                transition_count=max(0, len(trace) - 1),
                deviations=deviations,
            )
        )

    immutable_cases = tuple(cases)
    return ConformanceReport(
        cases=immutable_cases,
        case_count=len(immutable_cases),
        conforming_case_count=sum(case.conforms for case in immutable_cases),
        transition_count=sum(case.transition_count for case in immutable_cases),
        deviation_count=sum(len(case.deviations) for case in immutable_cases),
    )


def _case_id(trace: Trace, trace_index: int) -> str:
    case_id = trace.attributes.get("case_id")
    return str(case_id) if case_id is not None else str(trace_index)

