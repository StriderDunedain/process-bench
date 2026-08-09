"""Minimal runtime benchmarking for discovery algorithms."""

from dataclasses import dataclass
from statistics import fmean, median
from time import perf_counter
from typing import TypeVar

from procbench.discovery import DiscoveryAlgorithm
from procbench.event_log import EventLog

ModelT = TypeVar("ModelT")


@dataclass(frozen=True, slots=True)
class BenchmarkResult:
    """Runtime and input size recorded for one discovery trial."""

    algorithm_name: str
    case_count: int
    event_count: int
    runtime_seconds: float


@dataclass(frozen=True, slots=True)
class BenchmarkReport:
    """Immutable results and aggregate runtimes for repeated trials."""

    results: tuple[BenchmarkResult, ...]

    @property
    def mean_runtime_seconds(self) -> float:
        return fmean(result.runtime_seconds for result in self.results)

    @property
    def median_runtime_seconds(self) -> float:
        return median(result.runtime_seconds for result in self.results)


def benchmark(
    algorithm: DiscoveryAlgorithm[ModelT],
    log: EventLog,
    *,
    repetitions: int = 1,
) -> BenchmarkReport:
    """Time repeated discovery runs over an already-created event log."""

    if repetitions < 1:
        raise ValueError("repetitions must be at least one")

    algorithm_name = type(algorithm).__name__
    case_count = len(log)
    event_count = sum(len(trace) for trace in log)
    results: list[BenchmarkResult] = []

    for _ in range(repetitions):
        started_at = perf_counter()
        algorithm.discover(log)
        runtime_seconds = perf_counter() - started_at
        results.append(
            BenchmarkResult(
                algorithm_name=algorithm_name,
                case_count=case_count,
                event_count=event_count,
                runtime_seconds=runtime_seconds,
            )
        )

    return BenchmarkReport(tuple(results))

