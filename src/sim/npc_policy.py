from __future__ import annotations

from math import ceil

from sim.config import SimulationConfig
from sim.models import Company, CompanyStatus, Facility, ProductionRecipe, WorldState


def get_output_item_id(world: WorldState, company_id: str) -> str | None:
    for facility in sorted(
        (fac for fac in world.facilities.values() if fac.company_id == company_id),
        key=lambda fac: fac.id,
    ):
        if facility.recipe_ids:
            return world.recipes[facility.recipe_ids[0]].output_item_id
    return None


def desired_inventory_units(
    world: WorldState,
    facility: Facility,
    recipe: ProductionRecipe,
) -> float:
    item = world.items[recipe.output_item_id]
    days = 1.4
    if item.essential:
        days = 2.0
    elif item.category == "intermediate":
        days = 1.8
    elif item.category == "raw":
        days = 1.6
    return max(recipe.output_quantity * facility.capacity_per_epoch * days, recipe.output_quantity)


def determine_planned_batches(
    world: WorldState,
    config: SimulationConfig,
    company: Company,
    facility: Facility,
    recipe: ProductionRecipe,
) -> int:
    if company.status == CompanyStatus.INACTIVE and not company.anchor:
        return 0

    output_item_id = recipe.output_item_id
    inventory = world.inventory_for(company.id, output_item_id).quantity
    target_inventory = desired_inventory_units(world, facility, recipe)
    inventory_ratio = inventory / target_inventory if target_inventory else 0.0
    previous_offer = world.previous_offer_quantities.get((company.id, output_item_id), 0.0)
    previous_sales = world.previous_sales_by_company_item.get((company.id, output_item_id), 0.0)
    sell_through = previous_sales / previous_offer if previous_offer > 0 else 0.6

    if inventory_ratio >= 1.75:
        batches = max(1, ceil(facility.capacity_per_epoch * 0.2))
    elif inventory_ratio >= 1.2:
        batches = max(1, ceil(facility.capacity_per_epoch * 0.45))
    elif inventory_ratio >= 0.8:
        batches = max(1, ceil(facility.capacity_per_epoch * 0.7))
    else:
        batches = facility.capacity_per_epoch

    if sell_through >= config.price_adjustment.strong_sell_through and inventory_ratio < 0.9:
        batches = facility.capacity_per_epoch
    elif sell_through <= config.price_adjustment.weak_sell_through and inventory_ratio > 1.0:
        batches = max(1, batches - 1)

    if company.loss_streak >= 3 and not company.anchor:
        batches = max(0, batches - 1)
    if company.status == CompanyStatus.DISTRESSED and not company.anchor:
        batches = max(1, ceil(batches * 0.6))
    if company.anchor and world.items[output_item_id].essential:
        batches = max(batches, ceil(facility.capacity_per_epoch * 0.5))

    return max(0, min(facility.capacity_per_epoch, batches))


def estimate_unit_cost(
    world: WorldState,
    company: Company,
    facility: Facility,
    recipe: ProductionRecipe,
) -> float:
    input_cost = 0.0
    for recipe_input in recipe.inputs:
        inventory = world.inventory_for(company.id, recipe_input.item_id)
        reference_cost = inventory.average_cost or world.items[recipe_input.item_id].base_price
        input_cost += reference_cost * recipe_input.quantity
    labor_pool = world.labor_pools[facility.labor_pool_id]
    labor_cost = recipe.labor_hours * labor_pool.wage_rate * labor_pool.wage_index
    fixed_cost = facility.operating_cost + recipe.fixed_cost
    return (input_cost + labor_cost + fixed_cost) / max(recipe.output_quantity, 1.0)


def compute_offer_price(
    world: WorldState,
    config: SimulationConfig,
    company: Company,
    facility: Facility,
    recipe: ProductionRecipe,
    unit_cost: float,
) -> float:
    output_item_id = recipe.output_item_id
    current_markup = company.markup_by_item.get(output_item_id, company.target_margin)
    inventory = world.inventory_for(company.id, output_item_id).quantity
    target_inventory = desired_inventory_units(world, facility, recipe)
    inventory_ratio = inventory / target_inventory if target_inventory else 0.0
    previous_offer = world.previous_offer_quantities.get((company.id, output_item_id), 0.0)
    previous_sales = world.previous_sales_by_company_item.get((company.id, output_item_id), 0.0)
    sell_through = previous_sales / previous_offer if previous_offer > 0 else 0.6

    if (
        sell_through >= config.price_adjustment.strong_sell_through
        and inventory_ratio <= config.price_adjustment.tight_inventory_ratio
    ):
        current_markup += config.price_adjustment.max_increase_pct
    elif (
        sell_through <= config.price_adjustment.weak_sell_through
        and inventory_ratio >= config.price_adjustment.excess_inventory_ratio
    ):
        current_markup -= config.price_adjustment.max_decrease_pct
    elif company.loss_streak >= 2:
        current_markup += config.price_adjustment.max_increase_pct * 0.5
    else:
        current_markup = (current_markup * 0.7) + (company.target_margin * 0.3)

    current_markup = min(max(current_markup, 0.04), 0.65)
    company.markup_by_item[output_item_id] = current_markup

    base_price = world.items[output_item_id].base_price
    price = max(base_price * 0.8, unit_cost * (1.0 + current_markup))
    if inventory_ratio <= config.price_adjustment.tight_inventory_ratio:
        price *= 1.0 + (config.price_adjustment.max_increase_pct * 0.5)
    elif inventory_ratio >= config.price_adjustment.excess_inventory_ratio:
        price *= 1.0 - (config.price_adjustment.max_decrease_pct * 0.5)

    return round(max(price, 0.5), 2)
