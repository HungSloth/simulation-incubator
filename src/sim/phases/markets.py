from __future__ import annotations

from sim.config import SimulationConfig
from sim.models import ConsumerCohort, EventType, InstitutionalDemand, SellOffer, SimEvent, WorldState


def refresh_sell_offers(world: WorldState) -> list[SimEvent]:
    events: list[SimEvent] = []
    world.offers = {}
    for company_id in sorted(world.companies):
        plan = world.planned_operations.get(company_id)
        if plan is None:
            continue
        company = world.companies[company_id]
        recipe = world.recipes[plan.recipe_id]
        facility = world.facilities[plan.facility_id]
        inventory = world.inventory_for(company.id, recipe.output_item_id)
        quantity_available = max(0.0, inventory.quantity)
        if quantity_available <= 0:
            continue
        offer = SellOffer(
            id=f"offer_{world.epoch}_{company.id}_{recipe.output_item_id}",
            company_id=company.id,
            facility_id=facility.id,
            region_id=facility.region_id,
            item_id=recipe.output_item_id,
            quantity_available=quantity_available,
            price=round(plan.offer_price, 2),
            attributes=dict(world.items[recipe.output_item_id].attributes),
            quantity_initial=quantity_available,
        )
        world.offers[offer.id] = offer
        world.previous_offer_quantities[(company.id, recipe.output_item_id)] = quantity_available
        world.event_log.append(
            SimEvent(
                epoch=world.epoch,
                event_type=EventType.OFFER.value,
                region_id=facility.region_id,
                entity_id=offer.id,
                payload={
                    "company_id": company.id,
                    "item_id": offer.item_id,
                    "quantity_available": round(quantity_available, 4),
                    "price": offer.price,
                },
            )
        )
        events.append(world.event_log[-1])
    return events


def _record_sale(
    world: WorldState,
    offer: SellOffer,
    buyer_id: str,
    quantity: float,
    buyer_type: str,
) -> None:
    if quantity <= 0:
        return
    inventory = world.inventory_for(offer.company_id, offer.item_id)
    quantity = min(quantity, offer.quantity_available, inventory.quantity)
    if quantity <= 0:
        return
    offer.quantity_available -= quantity
    inventory.quantity -= quantity
    revenue = quantity * offer.price
    world.accounting.company_revenue[offer.company_id] = (
        world.accounting.company_revenue.get(offer.company_id, 0.0) + revenue
    )
    world.accounting.item_sold[offer.item_id] = world.accounting.item_sold.get(offer.item_id, 0.0) + quantity
    world.accounting.fulfilled_demand[offer.item_id] = (
        world.accounting.fulfilled_demand.get(offer.item_id, 0.0) + quantity
    )
    world.accounting.sales_by_company_item[(offer.company_id, offer.item_id)] = (
        world.accounting.sales_by_company_item.get((offer.company_id, offer.item_id), 0.0) + quantity
    )
    world.accounting.price_observations.setdefault(offer.item_id, []).append(offer.price)
    world.accounting.price_observations_by_region_item.setdefault(
        (offer.region_id, offer.item_id), []
    ).append(offer.price)
    world.previous_sales_by_company_item[(offer.company_id, offer.item_id)] = (
        world.previous_sales_by_company_item.get((offer.company_id, offer.item_id), 0.0) + quantity
    )
    world.event_log.append(
        SimEvent(
            epoch=world.epoch,
            event_type=EventType.SALE.value,
            region_id=offer.region_id,
            entity_id=offer.company_id,
            payload={
                "item_id": offer.item_id,
                "buyer_id": buyer_id,
                "buyer_type": buyer_type,
                "quantity": round(quantity, 4),
                "unit_price": offer.price,
            },
        )
    )


def _bread_offer_score(world: WorldState, config: SimulationConfig, offer: SellOffer) -> float:
    item = world.items[offer.item_id]
    reliability = offer.attributes.get("reliability", item.attributes.get("reliability", 50.0))
    availability_bonus = min(offer.quantity_available / max(offer.quantity_available, 1.0), 1.0)
    return (
        (100.0 - offer.price) * config.demand.bread_price_weight
        + reliability * config.demand.bread_reliability_weight
        + availability_bonus * 100.0 * config.demand.bread_availability_bonus
    )


def _boots_offer_score(
    config: SimulationConfig,
    offer: SellOffer,
    preference_weights: dict[str, float],
    institutional: bool,
) -> float:
    attrs = offer.attributes
    safety = attrs.get("safety_rating", 0.0)
    reliability = attrs.get("reliability", 0.0)
    if institutional:
        if safety < preference_weights.get("min_safety", config.demand.institutional_boot_min_safety):
            return float("-inf")
        if reliability < preference_weights.get(
            "min_reliability", config.demand.institutional_boot_min_reliability
        ):
            return float("-inf")
        return (
            (100.0 - offer.price) * config.demand.institutional_boot_price_weight
            + attrs.get("durability", 0.0) * config.demand.institutional_boot_durability_weight
            + safety * config.demand.institutional_boot_safety_weight
            + reliability * config.demand.institutional_boot_reliability_weight
        )
    return (
        (100.0 - offer.price) * config.demand.household_boot_price_weight
        + attrs.get("durability", 0.0) * config.demand.household_boot_durability_weight
        + attrs.get("style", 0.0) * config.demand.household_boot_style_weight
        + reliability * config.demand.household_boot_reliability_weight
    )


def _allocate_ranked_demand(
    world: WorldState,
    buyer_id: str,
    buyer_type: str,
    item_id: str,
    quantity: float,
    offers: list[SellOffer],
) -> float:
    remaining = quantity
    for offer in offers:
        if remaining <= 0:
            break
        trade_qty = min(remaining, offer.quantity_available)
        _record_sale(world, offer, buyer_id=buyer_id, quantity=trade_qty, buyer_type=buyer_type)
        remaining -= trade_qty
    return remaining


def clear_consumer_demand(world: WorldState, config: SimulationConfig) -> None:
    for cohort_id in sorted(world.consumer_cohorts):
        cohort = world.consumer_cohorts[cohort_id]
        for item_id, quantity in sorted(cohort.demand_per_epoch.items()):
            world.accounting.demand_total[item_id] = world.accounting.demand_total.get(item_id, 0.0) + quantity
            offers = sorted(
                [
                    offer
                    for offer in world.offers.values()
                    if offer.region_id == cohort.region_id and offer.item_id == item_id and offer.quantity_available > 0
                ],
                key=lambda offer: (
                    -(
                        _bread_offer_score(world, config, offer)
                        if item_id == "bread"
                        else _boots_offer_score(config, offer, cohort.preference_weights, False)
                    ),
                    offer.price,
                    offer.company_id,
                    offer.id,
                ),
            )
            unmet = _allocate_ranked_demand(world, cohort.id, cohort.kind, item_id, quantity, offers)
            world.accounting.unmet_demand[item_id] = world.accounting.unmet_demand.get(item_id, 0.0) + unmet


def clear_institutional_and_background_demand(world: WorldState, config: SimulationConfig) -> None:
    for demand_id in sorted(world.institutional_demands):
        demand = world.institutional_demands[demand_id]
        item_id = demand.item_id
        quantity = demand.units_per_epoch
        world.accounting.demand_total[item_id] = world.accounting.demand_total.get(item_id, 0.0) + quantity
        threshold_preferences = {
            "min_safety": demand.minimum_thresholds.get("safety_rating", config.demand.institutional_boot_min_safety),
            "min_reliability": demand.minimum_thresholds.get(
                "reliability", config.demand.institutional_boot_min_reliability
            ),
        }
        offers = sorted(
            [
                offer
                for offer in world.offers.values()
                if offer.region_id == demand.region_id and offer.item_id == item_id and offer.quantity_available > 0
            ],
            key=lambda offer: (
                -_boots_offer_score(config, offer, threshold_preferences, True),
                offer.price,
                offer.company_id,
                offer.id,
            ),
        )
        filtered_offers = [
            offer
            for offer in offers
            if _boots_offer_score(config, offer, threshold_preferences, True) != float("-inf")
        ]
        unmet = _allocate_ranked_demand(world, demand.id, "institution", item_id, quantity, filtered_offers)
        world.accounting.unmet_demand[item_id] = world.accounting.unmet_demand.get(item_id, 0.0) + unmet
