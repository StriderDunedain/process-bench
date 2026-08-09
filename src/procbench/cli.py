"""Command-line presentation layer for procbench."""

from __future__ import annotations

import argparse
import csv
from collections.abc import Sequence
from pathlib import Path

from procbench.alpha import AlphaMiner, AlphaModel
from procbench.benchmark import benchmark
from procbench.conformance import Transition, check_transition_conformance
from procbench.csv_loader import CSVLogError, load_csv_event_log
from procbench.directly_follows import DirectlyFollowsMiner, DirectlyFollowsModel
from procbench.discovery import DiscoveryAlgorithm
from procbench.performance import PerformanceAnalysisError, analyze_performance
from procbench.variants import variant_frequencies
from procbench.visualization import directly_follows_to_dot


def main(argv: Sequence[str] | None = None) -> int:
    """Run the procbench command-line interface."""

    parser = _parser()
    args = parser.parse_args(argv)
    try:
        args.handler(args)
    except (CSVLogError, PerformanceAnalysisError, CLIError, OSError, ValueError) as error:
        parser.error(str(error))
    return 0


class CLIError(ValueError):
    """Raised for invalid CLI-specific input."""


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="procbench",
        description="Small process-mining experiments",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    discover = subparsers.add_parser("discover", help="discover a process model")
    discover.add_argument("log", type=Path)
    discover.add_argument("--algorithm", choices=("dfg", "alpha"), default="dfg")
    discover.add_argument("--dot", type=Path)
    discover.set_defaults(handler=_discover)

    variants = subparsers.add_parser("variants", help="count trace variants")
    variants.add_argument("log", type=Path)
    variants.set_defaults(handler=_variants)

    performance = subparsers.add_parser(
        "performance", help="analyze adjacent-event durations"
    )
    performance.add_argument("log", type=Path)
    performance.set_defaults(handler=_performance)

    conformance = subparsers.add_parser(
        "conformance", help="check allowed adjacent transitions"
    )
    conformance.add_argument("log", type=Path)
    conformance.add_argument("--model", type=Path, required=True)
    conformance.set_defaults(handler=_conformance)

    benchmark_parser = subparsers.add_parser(
        "benchmark", help="benchmark discovery runtime"
    )
    benchmark_parser.add_argument("log", type=Path)
    benchmark_parser.add_argument(
        "--algorithm", choices=("dfg", "alpha"), default="dfg"
    )
    benchmark_parser.add_argument("--repetitions", type=int, default=1)
    benchmark_parser.set_defaults(handler=_benchmark)

    return parser


def _discover(args: argparse.Namespace) -> None:
    log = load_csv_event_log(args.log)
    algorithm = _algorithm(args.algorithm)
    model = algorithm.discover(log)
    print(f"Algorithm: {args.algorithm}")
    print(f"Cases: {len(log)}")
    print(f"Events: {sum(len(trace) for trace in log)}")

    if isinstance(model, DirectlyFollowsModel):
        print("Edges:")
        for (source, target), count in sorted(model.edge_counts.items()):
            print(f"  {source} -> {target}: {count}")
        if args.dot is not None:
            args.dot.write_text(directly_follows_to_dot(model), encoding="utf-8")
            print(f"DOT: {args.dot}")
    elif isinstance(model, AlphaModel):
        if args.dot is not None:
            raise CLIError("DOT export is currently available only for algorithm 'dfg'")
        _print_relations("Causality", model.causality)
        _print_relations("Parallelism", model.parallelism)
        _print_relations("No relation", model.no_relation)


def _variants(args: argparse.Namespace) -> None:
    frequencies = variant_frequencies(load_csv_event_log(args.log))
    print(f"Variants: {len(frequencies)}")
    for variant, count in sorted(
        frequencies.items(), key=lambda item: (-item[1], item[0])
    ):
        sequence = " -> ".join(variant) if variant else "<empty>"
        print(f"  {count}: {sequence}")


def _performance(args: argparse.Namespace) -> None:
    results = analyze_performance(load_csv_event_log(args.log))
    print(f"Edges: {len(results)}")
    for (source, target), result in sorted(results.items()):
        print(
            f"  {source} -> {target}: count={result.count}, "
            f"total={result.total_duration}, mean={result.mean_duration}, "
            f"median={result.median_duration}, min={result.min_duration}, "
            f"max={result.max_duration}"
        )


def _conformance(args: argparse.Namespace) -> None:
    log = load_csv_event_log(args.log)
    report = check_transition_conformance(
        log, _load_allowed_transitions(args.model)
    )
    for case in report.cases:
        for deviation in case.deviations:
            print(
                f"Case {case.case_id}, transition {deviation.position}: "
                f"{deviation.source} -> {deviation.target} not allowed"
            )
    print(f"Cases: {report.case_count}")
    print(f"Conforming cases: {report.conforming_case_count}")
    print(f"Transitions: {report.transition_count}")
    print(f"Deviations: {report.deviation_count}")


def _benchmark(args: argparse.Namespace) -> None:
    log = load_csv_event_log(args.log)
    report = benchmark(
        _algorithm(args.algorithm), log, repetitions=args.repetitions
    )
    print(f"Algorithm: {args.algorithm}")
    print(f"Repetitions: {len(report.results)}")
    for index, result in enumerate(report.results, start=1):
        print(f"  Trial {index}: {result.runtime_seconds:.9f} seconds")
    print(f"Mean: {report.mean_runtime_seconds:.9f} seconds")
    print(f"Median: {report.median_runtime_seconds:.9f} seconds")


def _algorithm(name: str) -> DiscoveryAlgorithm[object]:
    if name == "dfg":
        return DirectlyFollowsMiner()
    if name == "alpha":
        return AlphaMiner()
    raise CLIError(f"unknown algorithm: {name}")


def _load_allowed_transitions(path: Path) -> frozenset[Transition]:
    with path.open(newline="", encoding="utf-8") as model_file:
        reader = csv.DictReader(model_file)
        columns = reader.fieldnames
        if columns is None:
            raise CLIError("transition model CSV must contain a header row")
        missing = {"source", "target"}.difference(columns)
        if missing:
            raise CLIError(
                "transition model CSV is missing required columns: "
                + ", ".join(sorted(missing))
            )

        transitions: set[Transition] = set()
        for row_number, row in enumerate(reader, start=2):
            source = row.get("source")
            target = row.get("target")
            if not source or not source.strip() or not target or not target.strip():
                raise CLIError(
                    f"transition model CSV row {row_number} requires source and target"
                )
            transitions.add((source.strip(), target.strip()))
    return frozenset(transitions)


def _print_relations(name: str, relations: frozenset[tuple[str, str]]) -> None:
    print(f"{name}:")
    for source, target in sorted(relations):
        print(f"  {source} -> {target}")


if __name__ == "__main__":
    raise SystemExit(main())

