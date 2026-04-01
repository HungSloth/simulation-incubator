# simulation-incubator

Deterministic baseline economy simulation prototype for the AssistedEmpire
simulation layer.

## Goals

This repository implements a narrow, inspectable simulation incubator that:

- runs as a deterministic epoch-based state machine
- models a small NPC-only economy with explicit firms and facilities
- uses aggregated consumer cohorts, institutional demand, and labor pools
- includes stabilizers to prevent permanent market collapse
- emits per-epoch metrics, event logs, snapshots, and a stability report

The prototype intentionally avoids databases, APIs, UIs, and any LLM calls.

## Scope

The seeded world contains two regions and two supply chains:

1. staple goods: `grain -> flour -> bread`
2. manufactured goods: `leather + rubber + steel -> work_boots`

This is a simulation incubator, not a production service.

## Quick start

### 1. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install the package

```bash
pip install -e ".[dev]"
```

### 3. Run the simulation

```bash
python -m sim.cli run --seed 42 --epochs 250 --output-dir data/outputs/baseline_seed_42
```

Or use the console script:

```bash
sim-run run --seed 42 --epochs 250 --output-dir data/outputs/baseline_seed_42
```

## Test

Run the focused automated suite:

```bash
pytest
```

## Output files

A successful CLI run writes:

- `metrics.csv` — per-epoch summary metrics
- `events.jsonl` — structured event log
- `snapshots/epoch_XXXX.json` — periodic snapshots
- `final_snapshot.json` — final world state snapshot
- `stability_report.json` — summary of baseline stability checks

## Repository layout

```text
src/sim/          core simulation package
data/seeds/       seed world definitions
data/outputs/     generated simulation outputs
tests/            deterministic and stability-focused tests
docs/             design reference material from the starter
```

## Current implementation status

The repository is being built as a deterministic baseline economy simulator.
See the code under `src/sim/` for the simulation engine and supporting models.
