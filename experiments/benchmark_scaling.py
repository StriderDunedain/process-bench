"""Measure DirectlyFollowsMiner discovery scaling on synthetic event logs."""

from procbench import DirectlyFollowsMiner, benchmark, generate_synthetic_log

CASE_COUNTS = (100, 1_000, 10_000, 100_000)
PROCESS_VARIANTS = (
    ("Register", "Check", "Approve"),
    ("Register", "Check", "Reject"),
    ("Register", "Check", "Rework", "Check", "Approve"),
)
SEED = 42
REPETITIONS = 5


def main() -> None:
    """Generate logs outside timing and print a Markdown results table."""

    print("| cases | events | mean runtime (s) | median runtime (s) | events/s |")
    print("| ---: | ---: | ---: | ---: | ---: |")

    for case_count in CASE_COUNTS:
        log = generate_synthetic_log(
            PROCESS_VARIANTS,
            case_count,
            seed=SEED,
        )
        report = benchmark(
            DirectlyFollowsMiner(),
            log,
            repetitions=REPETITIONS,
        )
        event_count = report.results[0].event_count
        mean_runtime = report.mean_runtime_seconds
        throughput = event_count / mean_runtime
        print(
            f"| {case_count:,} | {event_count:,} | {mean_runtime:.6f} | "
            f"{report.median_runtime_seconds:.6f} | {throughput:,.0f} |"
        )


if __name__ == "__main__":
    main()

