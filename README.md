# process-bench

A small Python toolkit for **process discovery, analysis, and reproducible benchmarking**.

`process-bench` started as a way to learn process mining by implementing the algorithms rather than treating them as black boxes. The project grew around one design question:

> How can different discovery algorithms operate on the same event data and be evaluated without coupling the experiment to a particular model?

The result is a compact framework with immutable event logs, interchangeable discovery algorithms, deterministic synthetic workloads, and shared analysis and benchmarking tools.

## What it can do

Given traces such as:

```text
case-1    Register → Check → Approve
case-2    Register → Check → Reject
case-3    Register → Check → Rework → Check → Approve
```

`process-bench` supports:

* **Directly-Follows discovery** with transition, start, and end frequencies
* an educational **Alpha Miner** with causality, parallelism, and place candidates
* **trace-variant analysis**
* timestamp-based **performance analysis**
* lightweight **transition conformance checking**
* deterministic **synthetic event logs**
* **Graphviz DOT** visualization
* repeated, model-agnostic **runtime benchmarking**
* a small **CLI** over the library

<p align="center">
  <img src="docs/dfg.svg" width="650" alt="Directly-follows graph discovered from the example event log">
</p>

<p align="center"><em>Directly-follows graph generated from the included example event log.</em></p>

## Design

The core data model is deliberately independent of discovery:

```text
                 EventLog
                    │
       ┌────────────┼─────────────┐
       │            │             │
   Discovery     Analysis     Conformance
       │
       ▼
DiscoveryAlgorithm[ModelT]
     /                 \
DFG Miner           Alpha Miner
    │                   │
 DFG Model           Alpha Model
     \                 /
      └── benchmark ───┘
```

Discovery algorithms use a generic structural protocol:

```python
class DiscoveryAlgorithm(Protocol[ModelT]):
    def discover(self, log: EventLog) -> ModelT: ...
```

There is intentionally no universal `ProcessModel` base class. Different discovery methods may produce fundamentally different representations; only code that actually needs to understand a model should depend on its concrete type.

This means the same experimental machinery can run:

```python
benchmark(DirectlyFollowsMiner(), log, repetitions=5)
benchmark(AlphaMiner(), log, repetitions=5)
```

without knowing what either algorithm returns.

`Event`, `Trace`, and `EventLog` are immutable, so algorithms also cannot accidentally modify the shared input between experiments.

## Scaling

`DirectlyFollowsMiner` was benchmarked on deterministic synthetic event logs, with log generation excluded from the timed section:

|   Cases |  Events | Median runtime |     Throughput |
| ------: | ------: | -------------: | -------------: |
|     100 |     368 |     0.000214 s | 1.64M events/s |
|   1,000 |   3,670 |     0.002165 s | 1.69M events/s |
|  10,000 |  36,838 |     0.022220 s | 1.65M events/s |
| 100,000 | 366,704 |     0.224867 s | 1.64M events/s |

**Environment:** Python 3.14.6 · Linux 7.1.6-arch1-1 · AMD Ryzen 7 4700U

Throughput remains around **1.6M events/s** across roughly three orders of magnitude of input growth, consistent with approximately linear directly-follows counting on this workload.

The experiment is reproducible with:

```bash
python experiments/benchmark_scaling.py
```

A second experiment runs both discovery algorithms through the same benchmark interface:

```bash
python experiments/benchmark_algorithms.py
```

These benchmarks are intended as reproducible experiments and scaling checks, not universal performance claims.

## Usage

```bash
python -m pip install -e '.[dev]'
python -m pytest
```

Run discovery and export a graph:

```bash
procbench discover data/example_log.csv --algorithm dfg --dot process.dot
```

Or use the library directly:

```python
from procbench import DirectlyFollowsMiner, load_csv_event_log

log = load_csv_event_log("data/example_log.csv")
model = DirectlyFollowsMiner().discover(log)

print(model.edge_counts)
```

Other CLI commands expose variant, performance, benchmark, and conformance analysis.

## Scope

`process-bench` is intentionally an **educational and experimental implementation**, not a replacement for mature process-mining frameworks.

The Alpha Miner is deliberately compact and retains limitations around noise, short loops, and candidate-search complexity. Conformance checking is transition-based rather than alignment-based, and XES and model-quality metrics are not implemented yet.

Keeping that scope small is intentional: the goal is to make the route from **event log → algorithm → model → experiment** easy to inspect, modify, and reason about.
