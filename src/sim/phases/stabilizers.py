from __future__ import annotations

from sim.config import SimulationConfig
from sim.models import CompanyStatus, EventType, SimEvent, WorldState


def _region_item_key(region_id: str, item_id: str) -> str:
    return f"{region_id}:{item_id}"


def _available_supply(world: WorldState, region_id: str, item_id: str) -> float:
    total = 0.0
    for company_id, company in sorted(world.companies.items()):
        if company.region_id != region_id or company.status == CompanyStatus.INACTIVE:
            continue
        total += world.inventory_for(company_id, item_id).quantity
    return total


def apply_pre_epoch_stabilizers(world: WorldState, config: SimulationConfig) -> list[SimEvent]:
    events: list[SimEvent] = []
    for (region_id, item_id), market in sorted(world.background_markets.items()):
        supply = _available_supply(world, region_id, item_id)
        target = market.min_local_supply
        if supply < target:
            missing = target - supply
            import_qty = min(missing, target * config.stabilizer.max_import_share)
            if import_qty > 0:
                anchor_company = next(
                    (
                        company
                        for _, company in sorted(world.companies.items())
                        if company.region_id == region_id
                        and company.anchor
                        and company.status != CompanyStatus.INACTIVE
                    ),
                    None,
                )
                if anchor_company is not None:
                    inventory = world.inventory_for(anchor_company.id, item_id)
                    total_cost = import_qty * market.import_price * config.stabilizer.import_markup
                    inventory.average_cost = (
                        ((inventory.quantity * inventory.average_cost) + total_cost)
                        / (inventory.quantity + import_qty)
                        if inventory.quantity + import_qty > 0
                        else market.import_price
                    )
                    inventory.quantity += import_qty
                    world.accounting.company_costs[anchor_company.id] = (
                        world.accounting.company_costs.get(anchor_company.id, 0.0) + total_cost
                    )
                    world.accounting.imports_used[item_id] = (
                        world.accounting.imports_used.get(item_id, 0.0) + import_qty
                    )
                    event = SimEvent(
                        epoch=world.epoch,
                        event_type=EventType.IMPORT.value,
                        region_id=region_id,
                        entity_id=anchor_company.id,
                        payload={
                            "item_id": item_id,
                            "quantity": round(import_qty, 4),
                            "unit_price": round(market.import_price * config.stabilizer.import_markup, 4),
                        },
                    )
                    world.event_log.append(event)
                    events.append(event)
        elif supply > market.target_inventory:
            excess = supply - market.target_inventory
            export_qty = min(excess, market.export_cap, supply * config.stabilizer.max_export_share)
            if export_qty > 0:
                remaining = export_qty
                for company_id, company in sorted(world.companies.items()):
                    if company.region_id != region_id or company.status == CompanyStatus.INACTIVE:
                        continue
                    inventory = world.inventory_for(company_id, item_id)
                    if inventory.quantity <= 0:
                        continue
                    shipped = min(remaining, inventory.quantity)
                    if shipped <= 0:
                        continue
                    inventory.quantity -= shipped
                    revenue = shipped * market.export_price * config.stabilizer.export_discount
                    world.accounting.company_revenue[company_id] = (
                        world.accounting.company_revenue.get(company_id, 0.0) + revenue
                    )
                    world.accounting.exports_used[item_id] = (
                        world.accounting.exports_used.get(item_id, 0.0) + shipped
                    )
                    remaining -= shipped
                    event = SimEvent(
                        epoch=world.epoch,
                        event_type=EventType.EXPORT.value,
                        region_id=region_id,
                        entity_id=company_id,
                        payload={
                            "item_id": item_id,
                            "quantity": round(shipped, 4),
                            "unit_price": round(
                                market.export_price * config.stabilizer.export_discount, 4
                            ),
                        },
                    )
                    world.event_log.append(event)
                    events.append(event)
                    if remaining <= 0:
                        break
    return events


def maybe_backfill_essential_sectors(world: WorldState, config: SimulationConfig) -> list[SimEvent]:
    events: list[SimEvent] = []
    for (region_id, item_id), market in sorted(world.background_markets.items()):
        if not market.critical:
            continue
        key = _region_item_key(region_id, item_id)
        if world.shortage_streaks.get(key, 0) < config.stabilizer.backfill_shortage_epochs:
            continue
        for company_id, company in sorted(world.companies.items()):
            if company.region_id != region_id:
                continue
            if company.sector != item_id:
                continue
            if company.status == CompanyStatus.INACTIVE:
                company.status = CompanyStatus.DISTRESSED if not company.anchor else CompanyStatus.ACTIVE
                inventory = world.inventory_for(company_id, item_id)
                inventory.quantity += market.min_local_supply * 0.2
                event = SimEvent(
                    epoch=world.epoch,
                    event_type=EventType.BACKFILL.value,
                    region_id=region_id,
                    entity_id=company_id,
                    payload={
                        "item_id": item_id,
                        "restored_quantity": round(market.min_local_supply * 0.2, 4),
                    },
                )
                world.event_log.append(event)
                events.append(event)
                world.shortage_streaks[key] = 0
                break
    return events
