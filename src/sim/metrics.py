from __future__ import annotations

from statistics import fmean

from sim.models import CompanyStatus, EpochMetrics, EventType, SimEvent, WorldState, dataclass_to_dict


def _sum_inventory(world: WorldState, item_id: str) -> float:
    total = 0.0
    for (owner_id, inventory_item_id), inventory in sorted(world.inventories.items()):
        if inventory_item_id != item_id:
            continue
        company = world.companies.get(owner_id)
        if company is None or company.status == CompanyStatus.INACTIVE:
            continue
        total += inventory.quantity
    return total


def _avg_price(world: WorldState, item_id: str) -> float:
    prices = world.accounting.price_observations.get(item_id, [])
    if prices:
        return round(fmean(prices), 4)
    fallback = [
        offer.price
        for offer in sorted(world.offers.values(), key=lambda offer: offer.id)
        if offer.item_id == item_id
    ]
    if fallback:
        return round(fmean(fallback), 4)
    return round(world.items[item_id].base_price, 4)


def _fill_rate(world: WorldState, item_id: str) -> float:
    demand_total = world.accounting.demand_total.get(item_id, 0.0)
    if demand_total <= 0:
        return 1.0
    fulfilled = world.accounting.fulfilled_demand.get(item_id, 0.0)
    return round(fulfilled / demand_total, 4)


def compute_epoch_metrics(world: WorldState) -> EpochMetrics:
    labor_utilizations = [
        pool.utilization_last_epoch for _, pool in sorted(world.labor_pools.items())
    ]
    metrics = EpochMetrics(
        epoch=world.epoch,
        bread_avg_price=_avg_price(world, "bread"),
        work_boots_avg_price=_avg_price(world, "work_boots"),
        bread_fill_rate=_fill_rate(world, "bread"),
        work_boots_fill_rate=_fill_rate(world, "work_boots"),
        flour_fill_rate=_fill_rate(world, "flour"),
        bread_inventory=round(_sum_inventory(world, "bread"), 4),
        work_boots_inventory=round(_sum_inventory(world, "work_boots"), 4),
        flour_inventory=round(_sum_inventory(world, "flour"), 4),
        solvent_firms=sum(1 for company in world.companies.values() if company.status == CompanyStatus.ACTIVE),
        distressed_firms=sum(
            1 for company in world.companies.values() if company.status == CompanyStatus.DISTRESSED
        ),
        inactive_firms=sum(1 for company in world.companies.values() if company.status == CompanyStatus.INACTIVE),
        imports_used=round(sum(world.accounting.imports_used.values()), 4),
        exports_used=round(sum(world.accounting.exports_used.values()), 4),
        labor_utilization_avg=round(fmean(labor_utilizations) if labor_utilizations else 0.0, 4),
        bread_units_produced=round(world.accounting.item_produced.get("bread", 0.0), 4),
        work_boots_units_produced=round(world.accounting.item_produced.get("work_boots", 0.0), 4),
        flour_units_produced=round(world.accounting.item_produced.get("flour", 0.0), 4),
        bread_units_sold=round(world.accounting.item_sold.get("bread", 0.0), 4),
        work_boots_units_sold=round(world.accounting.item_sold.get("work_boots", 0.0), 4),
        flour_units_sold=round(world.accounting.item_sold.get("flour", 0.0), 4),
    )
    world.metrics_history.append(metrics)
    return metrics


def capture_snapshot(world: WorldState, metrics: EpochMetrics | None) -> dict[str, object]:
    companies = {}
    for company_id, company in sorted(world.companies.items()):
        companies[company_id] = {
            "name": company.name,
            "region_id": company.region_id,
            "sector": company.sector,
            "status": company.status.value,
            "cash": round(company.cash, 4),
            "last_epoch_profit": round(company.last_epoch_profit, 4),
            "last_epoch_revenue": round(company.last_epoch_revenue, 4),
            "last_epoch_cost": round(company.last_epoch_cost, 4),
        }

    inventories = {}
    for (owner_id, item_id), inventory in sorted(world.inventories.items()):
        inventories[f"{owner_id}:{item_id}"] = {
            "owner_id": owner_id,
            "item_id": item_id,
            "quantity": round(inventory.quantity, 4),
            "average_cost": round(inventory.average_cost, 4),
        }

    offers = {}
    for offer_id, offer in sorted(world.offers.items()):
        offers[offer_id] = {
            "company_id": offer.company_id,
            "region_id": offer.region_id,
            "item_id": offer.item_id,
            "quantity_available": round(offer.quantity_available, 4),
            "quantity_initial": round(offer.quantity_initial, 4),
            "price": round(offer.price, 4),
        }

    labor = {}
    for pool_id, pool in sorted(world.labor_pools.items()):
        labor[pool_id] = {
            "region_id": pool.region_id,
            "available_hours": round(pool.available_hours, 4),
            "reserved_hours": round(pool.reserved_hours, 4),
            "utilization_last_epoch": round(pool.utilization_last_epoch, 4),
            "wage_index": round(pool.wage_index, 4),
            "wage_rate": round(pool.wage_rate, 4),
        }

    snapshot = {
        "epoch": world.epoch,
        "metrics": dataclass_to_dict(metrics) if metrics is not None else None,
        "recipes": {
            recipe_id: dataclass_to_dict(recipe)
            for recipe_id, recipe in sorted(world.recipes.items())
        },
        "accounting": dataclass_to_dict(world.accounting),
        "companies": companies,
        "inventories": inventories,
        "offers": offers,
        "labor_pools": labor,
        "shortage_streaks": dict(sorted(world.shortage_streaks.items())),
        "market_health": {
            f"{region_id}:{item_id}": round(value, 4)
            for (region_id, item_id), value in sorted(world.market_health.items())
        },
    }
    world.event_log.append(
        SimEvent(
            epoch=world.epoch,
            event_type=EventType.SNAPSHOT.value,
            region_id=None,
            entity_id=f"snapshot_{world.epoch}",
            payload={
                "epoch": world.epoch,
                "has_metrics": metrics is not None,
            },
        )
    )
    return snapshot
