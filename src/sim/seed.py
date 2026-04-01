from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sim.models import (
    BackgroundMarket,
    Company,
    ConsumerCohort,
    Facility,
    InstitutionalDemand,
    InventoryBalance,
    ItemDefinition,
    LaborPool,
    ProductionRecipe,
    RecipeInput,
    Region,
    WorldState,
)


def load_seed_file(path: str | Path) -> dict[str, Any]:
    seed_path = Path(path)
    with seed_path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _require_sections(data: dict[str, Any], sections: list[str]) -> None:
    missing = [section for section in sections if section not in data]
    if missing:
        raise ValueError(f"Seed file missing sections: {', '.join(missing)}")


def _parse_recipe(recipe_data: dict[str, Any]) -> ProductionRecipe:
    inputs = [
        RecipeInput(item_id=item_id, quantity=float(quantity))
        for item_id, quantity in sorted(recipe_data.get("inputs", {}).items())
    ]
    return ProductionRecipe(
        id=recipe_data["id"],
        facility_type=recipe_data["facility_type"],
        output_item_id=recipe_data["output_item"],
        output_quantity=float(recipe_data["output_quantity"]),
        labor_pool_id=recipe_data["labor_pool"],
        labor_hours=float(recipe_data["labor_hours"]),
        inputs=inputs,
        fixed_cost=float(recipe_data.get("base_operating_cost", 0.0)),
    )


def _parse_company(company_data: dict[str, Any]) -> Company:
    region_id = company_data.get("region_id", company_data.get("region"))
    if not region_id:
        raise ValueError(f"Company {company_data.get('id', '<unknown>')} is missing region/region_id")
    return Company(
        id=company_data["id"],
        name=company_data["name"],
        region_id=region_id,
        sector=company_data.get("sector", ""),
        cash=float(company_data["cash"]),
        anchor=bool(company_data.get("anchor", False)),
        backfill_enabled=bool(company_data.get("backfill_enabled", False)),
        preferred_recipe_id=company_data.get("preferred_recipe_id"),
        markup_by_item={
            key: float(value) for key, value in sorted(company_data.get("markup_by_item", {}).items())
        },
    )


def _resolve_labor_pool_id(
    labor_pools: dict[str, LaborPool],
    region_id: str,
    labor_pool_name: str,
) -> str:
    matches = [
        pool.id
        for pool in sorted(labor_pools.values(), key=lambda pool: pool.id)
        if pool.region_id == region_id and pool.name == labor_pool_name
    ]
    if not matches:
        matches = [
            pool.id
            for pool in sorted(labor_pools.values(), key=lambda pool: pool.id)
            if pool.region_id == region_id and labor_pool_name in pool.id
        ]
    if not matches:
        raise ValueError(
            f"No labor pool found for region={region_id} and labor pool name={labor_pool_name}"
        )
    return matches[0]


def _parse_facility(
    facility_data: dict[str, Any],
    recipes: dict[str, ProductionRecipe],
    labor_pools: dict[str, LaborPool],
) -> Facility:
    recipe_id = facility_data["recipe_id"]
    recipe = recipes[recipe_id]
    region_id = facility_data.get("region_id", facility_data.get("region"))
    if not region_id:
        raise ValueError(f"Facility {facility_data['id']} is missing region/region_id")
    return Facility(
        id=facility_data["id"],
        company_id=facility_data["company_id"],
        region_id=region_id,
        facility_type=facility_data["facility_type"],
        capacity_per_epoch=int(facility_data["capacity"]),
        operating_cost=float(facility_data.get("operating_cost", 0.0)),
        labor_pool_id=_resolve_labor_pool_id(labor_pools, region_id, recipe.labor_pool_id),
        recipe_ids=[recipe_id],
    )


def _parse_inventory(inventory_data: dict[str, Any]) -> InventoryBalance:
    return InventoryBalance(
        owner_id=inventory_data["owner_id"],
        item_id=inventory_data["item_id"],
        quantity=float(inventory_data.get("quantity", 0.0)),
        average_cost=float(inventory_data.get("average_cost", 0.0)),
    )


def _parse_consumer_cohort(cohort_data: dict[str, Any]) -> ConsumerCohort:
    region_id = cohort_data.get("region_id", cohort_data.get("region"))
    if not region_id:
        raise ValueError(f"Consumer cohort {cohort_data['id']} is missing region/region_id")
    return ConsumerCohort(
        id=cohort_data["id"],
        region_id=region_id,
        kind=cohort_data.get("kind", "household"),
        population=int(cohort_data["population"]),
        demand_per_epoch={key: float(value) for key, value in sorted(cohort_data["demand"].items())},
        preference_weights={
            key: float(value) for key, value in sorted(cohort_data["preference_weights"].items())
        },
    )


def _parse_institutional_demand(demand_data: dict[str, Any]) -> InstitutionalDemand:
    region_id = demand_data.get("region_id", demand_data.get("region"))
    if not region_id:
        raise ValueError(f"Institutional demand {demand_data['id']} is missing region/region_id")
    item_id = demand_data.get("item_id")
    units = demand_data.get("units_per_epoch")
    if not item_id or units is None:
        raise ValueError(f"Institutional demand {demand_data['id']} must define item_id and units_per_epoch")
    return InstitutionalDemand(
        id=demand_data["id"],
        region_id=region_id,
        item_id=item_id,
        units_per_epoch=float(units),
        preference_weights={
            key: float(value) for key, value in sorted(demand_data["preference_weights"].items())
        },
        minimum_thresholds={
            key: float(value)
            for key, value in sorted(demand_data.get("minimum_thresholds", {}).items())
        },
    )


def _parse_labor_pool(pool_data: dict[str, Any]) -> LaborPool:
    region_id = pool_data.get("region_id", pool_data.get("region"))
    if not region_id:
        raise ValueError(f"Labor pool {pool_data['id']} is missing region/region_id")
    name = pool_data.get("name", pool_data.get("skill", pool_data["id"]))
    return LaborPool(
        id=pool_data["id"],
        region_id=region_id,
        name=name,
        available_hours=float(pool_data["available_hours"]),
        base_hours=float(pool_data["available_hours"]),
        wage_rate=float(pool_data.get("wage_rate", pool_data.get("wage", 0.0))),
    )


def _parse_background_market(market_data: dict[str, Any]) -> BackgroundMarket:
    region_id = market_data.get("region_id", market_data.get("region"))
    if not region_id:
        raise ValueError(
            f"Background market for {market_data.get('item_id', '<unknown>')} is missing region/region_id"
        )
    return BackgroundMarket(
        item_id=market_data["item_id"],
        region_id=region_id,
        import_price=float(market_data["import_price"]),
        export_price=float(market_data["export_price"]),
        min_local_supply=float(market_data.get("min_local_supply", market_data.get("minimum_stock", 0.0))),
        target_inventory=float(
            market_data.get("max_desired_inventory", market_data.get("target_stock", 0.0))
        ),
        import_cap=float(market_data.get("import_cap", market_data.get("maximum_import", 0.0) or 0.0)),
        export_cap=float(market_data.get("export_cap", market_data.get("maximum_export", 0.0))),
        critical=bool(market_data.get("critical", False)),
    )


def world_from_seed_data(data: dict[str, Any]) -> WorldState:
    _require_sections(
        data,
        [
            "regions",
            "items",
            "recipes",
            "companies",
            "facilities",
            "inventories",
            "consumer_cohorts",
            "institutional_demands",
            "labor_pools",
            "background_markets",
        ],
    )

    regions = {
        region_data["id"]: Region(**region_data)
        for region_data in sorted(data["regions"], key=lambda entry: entry["id"])
    }
    items = {
        item_data["id"]: ItemDefinition(
            id=item_data["id"],
            name=item_data["name"],
            category=item_data["category"],
            base_price=float(item_data["base_price"]),
            essential=bool(item_data.get("essential", False)),
            attributes={
                key: float(value) for key, value in sorted(item_data.get("attributes", {}).items())
            },
        )
        for item_data in sorted(data["items"], key=lambda entry: entry["id"])
    }
    recipes = {
        recipe_data["id"]: _parse_recipe(recipe_data)
        for recipe_data in sorted(data["recipes"], key=lambda entry: entry["id"])
    }
    companies = {
        company_data["id"]: _parse_company(company_data)
        for company_data in sorted(data["companies"], key=lambda entry: entry["id"])
    }
    labor_pools = {
        pool_data["id"]: _parse_labor_pool(pool_data)
        for pool_data in sorted(data["labor_pools"], key=lambda entry: entry["id"])
    }
    facilities = {
        facility_data["id"]: _parse_facility(facility_data, recipes, labor_pools)
        for facility_data in sorted(data["facilities"], key=lambda entry: entry["id"])
    }

    inventories: dict[tuple[str, str], InventoryBalance] = {}
    for inventory_data in sorted(
        data["inventories"], key=lambda entry: (entry["owner_id"], entry["item_id"])
    ):
        inventory = _parse_inventory(inventory_data)
        inventories[(inventory.owner_id, inventory.item_id)] = inventory

    consumer_cohorts = {
        cohort_data["id"]: _parse_consumer_cohort(cohort_data)
        for cohort_data in sorted(data["consumer_cohorts"], key=lambda entry: entry["id"])
    }
    institutional_demands = {
        demand_data["id"]: _parse_institutional_demand(demand_data)
        for demand_data in sorted(data["institutional_demands"], key=lambda entry: entry["id"])
    }
    background_markets = {
        (market.region_id, market.item_id): market
        for market in (
            _parse_background_market(market_data)
            for market_data in sorted(
                data["background_markets"], key=lambda entry: (entry.get("region", ""), entry["item_id"])
            )
        )
    }

    world = WorldState(
        epoch=0,
        regions=regions,
        items=items,
        recipes=recipes,
        companies=companies,
        facilities=facilities,
        inventories=inventories,
        consumer_cohorts=consumer_cohorts,
        institutional_demands=institutional_demands,
        labor_pools=labor_pools,
        background_markets=background_markets,
    )
    validate_world(world)
    return world


def load_world(path: str | Path) -> WorldState:
    return world_from_seed_data(load_seed_file(path))


def validate_world(world: WorldState) -> None:
    if not world.regions:
        raise ValueError("Seed world must define at least one region.")
    if not world.items:
        raise ValueError("Seed world must define at least one item.")
    if not world.companies:
        raise ValueError("Seed world must define at least one company.")
    if not world.facilities:
        raise ValueError("Seed world must define at least one facility.")

    for company in world.companies.values():
        if company.region_id not in world.regions:
            raise ValueError(f"Company {company.id} references unknown region {company.region_id}")

    for facility in world.facilities.values():
        if facility.company_id not in world.companies:
            raise ValueError(f"Facility {facility.id} references unknown company {facility.company_id}")
        if facility.region_id not in world.regions:
            raise ValueError(f"Facility {facility.id} references unknown region {facility.region_id}")
        for recipe_id in facility.recipe_ids:
            if recipe_id not in world.recipes:
                raise ValueError(f"Facility {facility.id} references unknown recipe {recipe_id}")
        if facility.labor_pool_id not in world.labor_pools:
            raise ValueError(f"Facility {facility.id} references unknown labor pool {facility.labor_pool_id}")

    for inventory in world.inventories.values():
        if inventory.owner_id not in world.companies:
            raise ValueError(f"Inventory owner {inventory.owner_id} is not a known company")
        if inventory.item_id not in world.items:
            raise ValueError(f"Inventory item {inventory.item_id} is not a known item")

    for recipe in world.recipes.values():
        if recipe.output_item_id not in world.items:
            raise ValueError(f"Recipe {recipe.id} references unknown output item {recipe.output_item_id}")
        for recipe_input in recipe.inputs:
            if recipe_input.item_id not in world.items:
                raise ValueError(
                    f"Recipe {recipe.id} references unknown input item {recipe_input.item_id}"
                )
        if not any(pool.name == recipe.labor_pool_id for pool in world.labor_pools.values()):
            raise ValueError(
                f"Recipe {recipe.id} references unknown labor pool name {recipe.labor_pool_id}"
            )

    if "bread" not in world.items or "work_boots" not in world.items:
        raise ValueError("Seed world must contain bread and work_boots items.")


def load_seed_world(path: str | Path) -> WorldState:
    return load_world(path)

