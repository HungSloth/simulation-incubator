from __future__ import annotations

import random

from sim.config import DEFAULT_CONFIG, SimulationConfig
from sim.metrics import capture_snapshot, compute_epoch_metrics
from sim.models import EpochAccounting, SimulationResult, WorldState
from sim.phases.labor import refresh_labor_market
from sim.phases.markets import (
    clear_consumer_demand,
    clear_institutional_and_background_demand,
    refresh_sell_offers,
)
from sim.phases.planning import plan_company_operations
from sim.phases.production import execute_production
from sim.phases.settlement import settle_finances_and_insolvency
from sim.phases.stabilizers import apply_pre_epoch_stabilizers, maybe_backfill_essential_sectors
from sim.reporting import build_stability_report


def _reset_epoch_accounting(world: WorldState) -> None:
    world.accounting = EpochAccounting(previous_epoch_shortages=dict(world.shortage_streaks))
    world.previous_sales_by_company_item = {}
    world.planned_operations = {}
    world.offers = {}


def run_simulation(world: WorldState, config: SimulationConfig) -> SimulationResult:
    rng = random.Random(config.seed)
    metrics: list = []
    snapshots: list[dict[str, object]] = []
    history: list[dict[str, object]] = []
    world.metrics_history = []

    for epoch in range(1, config.epochs + 1):
        world.epoch = epoch
        _reset_epoch_accounting(world)

        apply_pre_epoch_stabilizers(world, config)
        refresh_labor_market(world, config)
        plan_company_operations(world, config, rng)
        execute_production(world)
        refresh_sell_offers(world)
        clear_consumer_demand(world, config)
        clear_institutional_and_background_demand(world, config)
        settle_finances_and_insolvency(world, config)
        maybe_backfill_essential_sectors(world, config)

        epoch_metrics = compute_epoch_metrics(world)
        metrics.append(epoch_metrics)
        world.metrics_history.append(epoch_metrics)

        epoch_snapshot = capture_snapshot(world, epoch_metrics)
        history.append(epoch_snapshot)
        if config.snapshot.include_epoch_snapshots and (
            epoch == 1 or epoch == config.epochs or epoch % config.snapshot.cadence == 0
        ):
            world.snapshots.append(epoch_snapshot)
            snapshots.append(epoch_snapshot)

    final_snapshot = capture_snapshot(world, metrics[-1] if metrics else None)
    if not snapshots or snapshots[-1]["epoch"] != final_snapshot["epoch"]:
        world.snapshots.append(final_snapshot)
        snapshots.append(final_snapshot)

    stability_report = build_stability_report(world, metrics)
    return SimulationResult(
        final_state=world,
        metrics=metrics,
        events=list(world.event_log),
        snapshots=snapshots,
        stability_report=stability_report,
        history=history,
    )


class SimulationEngine:
    def __init__(self, config: SimulationConfig | None = None) -> None:
        self.config = config or DEFAULT_CONFIG

    def run(self, world: WorldState) -> SimulationResult:
        return run_simulation(world, self.config)
