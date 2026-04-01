from __future__ import annotations

from sim.config import SimulationConfig
from sim.models import EventType, SimEvent, WorldState


def refresh_labor_market(world: WorldState, config: SimulationConfig) -> list[SimEvent]:
    events: list[SimEvent] = []
    for pool_id in sorted(world.labor_pools):
        pool = world.labor_pools[pool_id]
        prior_utilization = pool.utilization_last_epoch
        if prior_utilization > 0.95:
            pool.wage_index = min(
                config.labor.wage_ceiling,
                pool.wage_index + config.labor.wage_pressure_sensitivity,
            )
        elif prior_utilization < 0.60:
            pool.wage_index = max(
                config.labor.wage_floor,
                pool.wage_index - config.labor.recovery_rate * config.labor.wage_pressure_sensitivity,
            )
        else:
            midpoint = 1.0
            pool.wage_index += (midpoint - pool.wage_index) * 0.15
            pool.wage_index = min(config.labor.wage_ceiling, max(config.labor.wage_floor, pool.wage_index))
        pool.available_hours = pool.base_hours
        pool.reserved_hours = 0.0
        events.append(
            SimEvent(
                epoch=world.epoch,
                event_type=EventType.LABOR.value,
                region_id=pool.region_id,
                entity_id=pool.id,
                payload={
                    "wage_index": round(pool.wage_index, 4),
                    "available_hours": round(pool.available_hours, 4),
                    "prior_utilization": round(prior_utilization, 4),
                },
            )
        )
    return events
