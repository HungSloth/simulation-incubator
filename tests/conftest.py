from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import pytest

from sim.config import SimulationConfig
from sim.engine import run_simulation
from sim.models import dataclass_to_dict
from sim.seed import load_world as load_seed_world


@pytest.fixture()
def base_config(tmp_path: Path) -> SimulationConfig:
    config = SimulationConfig(
        seed=42,
        epochs=40,
        output_dir=str(tmp_path / "outputs"),
    )
    config.snapshot.cadence = 10
    return config


def run_for_test(config: SimulationConfig):
    world = load_seed_world(config.seed_path)
    return run_simulation(world, config)


def stable_metrics_digest(result) -> str:
    payload = {
        "metrics": [dataclass_to_dict(metric) for metric in result.metrics],
        "events": [dataclass_to_dict(event) for event in result.events],
        "report": result.stability_report,
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def read_metrics_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


@pytest.fixture(name="load_world")
def load_world_fixture():
    def _loader():
        return load_seed_world("data/seeds/world_v1.json")

    return _loader


@pytest.fixture()
def digest_result():
    return stable_metrics_digest


@pytest.fixture()
def run_short_simulation():
    def _runner(seed: int = 42, epochs: int = 40):
        config = SimulationConfig(seed=seed, epochs=epochs)
        return run_for_test(config)

    return _runner


@pytest.fixture()
def run_long_simulation():
    def _runner(seed: int = 42, epochs: int = 250):
        config = SimulationConfig(seed=seed, epochs=epochs)
        config.snapshot.cadence = 25
        return run_for_test(config)

    return _runner
