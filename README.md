# procbench

`procbench` is a small, strongly typed Python framework for reproducible
process-mining experiments. It keeps event data, discovery algorithms, model
representations, and evaluation utilities separate so algorithms can be
exchanged without changing experiment code.

## Architecture

The immutable domain model consists of `Event`, `Trace`, and `EventLog`.
Discovery algorithms implement the generic structural protocol
`DiscoveryAlgorithm[ModelT]`:

```python
class DiscoveryAlgorithm(Protocol[ModelT]):
    def discover(self, log: EventLog) -> ModelT: ...
```

An algorithm may therefore return its own model representation. Callers such
as the benchmarking layer can accept any discovery algorithm without knowing
that representation's concrete type. This makes it possible to compare, for
example, frequency-oriented directly-follows discovery with an Alpha-style
footprint while keeping data loading and benchmark code unchanged.

## Implemented features

- Immutable event-log domain objects
- CSV event-log loading with timestamp parsing
- Directly-follows discovery
- Educational Alpha-style footprint discovery
- Deterministic Graphviz DOT export for directly-follows models
- Activity-sequence variant frequencies
- Seeded synthetic event-log generation
- Repeated wall-clock runtime benchmarking
- Adjacent-event duration analysis
- Lightweight transition-based conformance checking
- Thin command-line interface for existing library operations

## Example

```python
from procbench import DirectlyFollowsMiner, load_csv_event_log, variant_frequencies

log = load_csv_event_log("data/example_log.csv")
variants = variant_frequencies(log)
model = DirectlyFollowsMiner().discover(log)

print(variants)
print(model.edge_counts)
```

The educational `AlphaMiner` derives directly-follows, causality, parallelism,
and no-relation footprints plus maximal place candidates:

```python
from procbench import AlphaMiner

alpha_model = AlphaMiner().discover(log)
print(alpha_model.causality)
print(alpha_model.places)
```

This does not construct a full Petri net. It is not robust to noise, handles
short loops weakly, uses an exponential candidate search, and is intended for
education rather than production process discovery.

Export the discovered model as Graphviz DOT text without requiring a Graphviz
Python package:

```python
from procbench import directly_follows_to_dot

dot = directly_follows_to_dot(model)
print(dot)
```

Analyze elapsed time between adjacent activities using event timestamps:

```python
from procbench import analyze_performance

performance = analyze_performance(log)
print(performance[("Register", "Check")].mean_duration)
```

Perform lightweight conformance checking against allowed adjacent
transitions (this is not a Petri-net alignment):

```python
from procbench import check_transition_conformance

allowed = {("Register", "Check"), ("Check", "Approve"), ("Check", "Reject")}
report = check_transition_conformance(log, allowed)
print(report.deviation_count)
print(report.cases)
```

## Command line

Install the project in editable mode to make the `procbench` command
available:

```bash
python -m pip install -e .
```

Run discovery and export a DFG as DOT:

```bash
procbench discover data/example_log.csv --algorithm dfg --dot process.dot
```

Run the other analyses:

```bash
procbench variants data/example_log.csv
procbench performance data/example_log.csv
procbench benchmark data/example_log.csv --algorithm dfg --repetitions 10
```

Lightweight conformance expects a model CSV with `source,target` columns:

```csv
source,target
Register,Check
Check,Approve
Check,Reject
```

```bash
procbench conformance data/example_log.csv --model allowed_transitions.csv
```

## Scaling experiment

Run the reproducible DFG scaling experiment after installing the package:

```bash
python experiments/benchmark_scaling.py
```

The experiment generates synthetic logs containing 100, 1,000, 10,000, and
100,000 cases from the same configured process and fixed seed. It runs five
discovery trials per size and prints a Markdown table with runtime and
throughput results suitable for copying into this README.

When publishing results, record the CPU, memory, operating system, Python
version, and procbench version or commit. Benchmark results are illustrative,
not universal: machine load, interpreter version, and hardware affect them.
The measured section contains only `DirectlyFollowsMiner.discover()`; synthetic
log generation and CSV parsing are not included.

Compare both discovery algorithms on the same pre-generated synthetic log:

```bash
python experiments/benchmark_algorithms.py
```

## Planned features

- XES loading
- Benchmarking several algorithms across several log sizes
- Production-grade discovery algorithms
- Additional model presentation formats
- Petri-net alignment-based conformance checking
