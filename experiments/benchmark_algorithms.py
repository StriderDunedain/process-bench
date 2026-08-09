"""Compare the two educational discovery algorithms on one synthetic log."""

from procbench import (
    AlphaMiner,
    DirectlyFollowsMiner,
    benchmark,
    generate_synthetic_log,
)

CASE_COUNT = 10_000
PROCESS_VARIANTS = (
    ("Register", "Check", "Approve"),
    ("Register", "Check", "Reject"),
    ("Register", "Check", "Rework", "Check", "Approve"),
)
SEED = 42
REPETITIONS = 5


def main() -> None:
    """Benchmark both algorithms without timing synthetic-log generation."""

    log = generate_synthetic_log(PROCESS_VARIANTS, CASE_COUNT, seed=SEED)
    print("| algorithm | cases | events | mean runtime (s) | median runtime (s) |")
    print("| :--- | ---: | ---: | ---: | ---: |")

    for algorithm in (DirectlyFollowsMiner(), AlphaMiner()):
        report = benchmark(algorithm, log, repetitions=REPETITIONS)
        result = report.results[0]
        print(
            f"| {result.algorithm_name} | {result.case_count:,} | "
            f"{result.event_count:,} | {report.mean_runtime_seconds:.6f} | "
            f"{report.median_runtime_seconds:.6f} |"
        )


if __name__ == "__main__":
    main()
