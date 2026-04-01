from __future__ import annotations

import random

from sim.config import SimulationConfig
from sim.models import CompanyPlan, EventType, SimEvent, WorldState
from sim.npc_policy import compute_offer_price, determine_planned_batches, estimate_unit_cost


def _supplier_price(world: WorldState, supplier_id: str, item_id: str) -> float:
    inventory = world.inventory_for(supplier_id, item_id)
    company = world.companies[supplier_id]
    markup = company.markup_by_item.get(item_id, max(company.target_margin * 0.5, 0.04))
    reference_cost = inventory.average_cost or world.items[item_id].base_price
    return round(reference_cost * (1.0 + markup), 2)


def _procure_inputs(
    world: WorldState,
    company_id: str,
    item_id: str,
    quantity_needed: float,
    region_id: str,
) -> float:
    purchased = 0.0
    buyers_inventory = world.inventory_for(company_id, item_id)
    candidate_suppliers: list[tuple[float, str]] = []
    for supplier_id, supplier in sorted(world.companies.items()):
        if supplier_id == company_id or supplier.status.value == "inactive":
            continue
        if supplier.region_id != region_id:
            continue
        supplier_inventory = world.inventory_for(supplier_id, item_id)
        if supplier_inventory.quantity <= 0:
            continue
        candidate_suppliers.append((_supplier_price(world, supplier_id, item_id), supplier_id))

    for supplier_price, supplier_id in sorted(candidate_suppliers, key=lambda value: (value[0], value[1])):
        if purchased >= quantity_needed:
            break
        supplier_inventory = world.inventory_for(supplier_id, item_id)
        available = max(0.0, supplier_inventory.quantity)
        if available <= 0:
            continue
        trade_qty = min(quantity_needed - purchased, available)
        if trade_qty <= 0:
            continue
        supplier_inventory.quantity -= trade_qty
        total_cost = trade_qty * supplier_price
        buyers_inventory.average_cost = (
            ((buyers_inventory.quantity * buyers_inventory.average_cost) + total_cost)
            / (buyers_inventory.quantity + trade_qty)
            if (buyers_inventory.quantity + trade_qty) > 0
            else supplier_price
        )
        buyers_inventory.quantity += trade_qty
        purchased += trade_qty
        world.accounting.company_revenue[supplier_id] = (
            world.accounting.company_revenue.get(supplier_id, 0.0) + total_cost
        )
        world.accounting.company_costs[company_id] = (
            world.accounting.company_costs.get(company_id, 0.0) + total_cost
        )
        world.event_log.append(
            SimEvent(
                epoch=world.epoch,
                event_type=EventType.PROCUREMENT.value,
                region_id=region_id,
                entity_id=company_id,
                payload={
                    "item_id": item_id,
                    "supplier_id": supplier_id,
                    "quantity": round(trade_qty, 4),
                    "unit_price": supplier_price,
                },
            )
        )
    return purchased


def plan_company_operations(world: WorldState, config: SimulationConfig, rng: random.Random) -> None:
    world.planned_operations = {}
    for company_id in sorted(world.companies):
        company = world.companies[company_id]
        if company.status.value == "inactive" and not company.anchor:
            continue
        facilities = sorted(
            (facility for facility in world.facilities.values() if facility.company_id == company_id),
            key=lambda facility: facility.id,
        )
        for facility in facilities:
            if not facility.recipe_ids:
                continue
            recipe_id = company.preferred_recipe_id or facility.recipe_ids[0]
            recipe = world.recipes[recipe_id]
            desired_batches = determine_planned_batches(world, config, company, facility, recipe)
            if desired_batches <= 0:
                continue

            labor_pool = world.labor_pools[facility.labor_pool_id]
            labor_capacity_batches = int(
                max(0.0, labor_pool.available_hours - labor_pool.reserved_hours) // max(recipe.labor_hours, 1.0)
            )
            planned_batches = min(desired_batches, labor_capacity_batches)
            if planned_batches <= 0:
                continue

            for recipe_input in recipe.inputs:
                required_qty = planned_batches * recipe_input.quantity
                inventory = world.inventory_for(company.id, recipe_input.item_id)
                if inventory.quantity + 1e-9 < required_qty:
                    _procure_inputs(
                        world=world,
                        company_id=company.id,
                        item_id=recipe_input.item_id,
                        quantity_needed=required_qty - inventory.quantity,
                        region_id=facility.region_id,
                    )

            for recipe_input in recipe.inputs:
                inventory = world.inventory_for(company.id, recipe_input.item_id)
                possible_batches = int(inventory.quantity // recipe_input.quantity) if recipe_input.quantity > 0 else planned_batches
                planned_batches = min(planned_batches, possible_batches)
            if planned_batches <= 0:
                continue

            reserved_hours = planned_batches * recipe.labor_hours
            labor_pool.reserved_hours += reserved_hours
            planned_output = planned_batches * recipe.output_quantity
            unit_cost = estimate_unit_cost(world, company, facility, recipe)
            unit_cost *= 1.0 + (rng.random() - 0.5) * 0.01
            offer_price = compute_offer_price(world, config, company, facility, recipe, unit_cost)
            world.planned_operations[company.id] = CompanyPlan(
                company_id=company.id,
                facility_id=facility.id,
                recipe_id=recipe.id,
                planned_batches=planned_batches,
                planned_output=planned_output,
                reserved_hours=reserved_hours,
                planned_unit_cost=unit_cost,
                offer_price=offer_price,
            )
            world.event_log.append(
                SimEvent(
                    epoch=world.epoch,
                    event_type=EventType.PRICE.value,
                    region_id=facility.region_id,
                    entity_id=company.id,
                    payload={
                        "recipe_id": recipe.id,
                        "planned_batches": planned_batches,
                        "planned_output": round(planned_output, 4),
                        "planned_unit_cost": round(unit_cost, 4),
                        "offer_price": round(offer_price, 4),
                    },
                )
            )
