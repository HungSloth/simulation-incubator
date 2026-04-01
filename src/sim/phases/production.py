from __future__ import annotations

from sim.models import EventType, SellOffer, SimEvent, WorldState


def execute_production(world: WorldState) -> list[SimEvent]:
    events: list[SimEvent] = []
    for company_id in sorted(world.planned_operations):
        plan = world.planned_operations[company_id]
        recipe = world.recipes[plan.recipe_id]
        facility = world.facilities[plan.facility_id]
        company = world.companies[company_id]
        labor_pool = world.labor_pools[facility.labor_pool_id]

        if plan.planned_batches <= 0:
            continue

        for recipe_input in recipe.inputs:
            input_inventory = world.inventory_for(company_id, recipe_input.item_id)
            consumed_quantity = plan.planned_batches * recipe_input.quantity
            input_inventory.quantity = max(0.0, input_inventory.quantity - consumed_quantity)
            world.accounting.production_inputs_consumed[recipe_input.item_id] = (
                world.accounting.production_inputs_consumed.get(recipe_input.item_id, 0.0) + consumed_quantity
            )

        labor_hours = plan.planned_batches * recipe.labor_hours
        world.accounting.labor_hours_used[labor_pool.id] = (
            world.accounting.labor_hours_used.get(labor_pool.id, 0.0) + labor_hours
        )

        output_inventory = world.inventory_for(company_id, recipe.output_item_id)
        new_total_quantity = output_inventory.quantity + plan.planned_output
        output_inventory.average_cost = (
            ((output_inventory.quantity * output_inventory.average_cost) + (plan.planned_output * plan.planned_unit_cost))
            / new_total_quantity
            if new_total_quantity > 0
            else plan.planned_unit_cost
        )
        output_inventory.quantity = new_total_quantity

        world.accounting.item_produced[recipe.output_item_id] = (
            world.accounting.item_produced.get(recipe.output_item_id, 0.0) + plan.planned_output
        )
        world.accounting.facility_outputs[facility.id] = {
            "recipe_id": recipe.id,
            "batches": plan.planned_batches,
            "item_id": recipe.output_item_id,
            "quantity": round(plan.planned_output, 4),
            "unit_cost": round(plan.planned_unit_cost, 4),
        }

        production_event = SimEvent(
            epoch=world.epoch,
            event_type=EventType.PRODUCTION.value,
            region_id=facility.region_id,
            entity_id=company_id,
            payload={
                "recipe_id": recipe.id,
                "batches": plan.planned_batches,
                "output_item_id": recipe.output_item_id,
                "output_quantity": round(plan.planned_output, 4),
                "unit_cost": round(plan.planned_unit_cost, 4),
            },
        )
        events.append(production_event)
        world.event_log.append(production_event)

    return events
