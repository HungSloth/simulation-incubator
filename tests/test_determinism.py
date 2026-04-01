from __future__ import annotations

from sim.config import SimulationConfig
from sim.engine import run_simulation


def test_same_seed_produces_identical_results(load_world, digest_result) -> None:
    config = SimulationConfig(seed=42, epochs=60)
    result_one = run_simulation(load_world(), config)
    result_two = run_simulation(load_world(), config)

    assert digest_result(result_one) == digest_result(result_two)


def test_different_seed_changes_output(load_world, digest_result) -> None:
    result_one = run_simulation(load_world(), SimulationConfig(seed=42, epochs=60))
    result_two = run_simulation(load_world(), SimulationConfig(seed=43, epochs=60))

    assert digest_result(result_one) != digest_result(result_two)
