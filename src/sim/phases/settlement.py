from __future__ import annotations

from sim.config import SimulationConfig
from sim.models import CompanyStatus, EventType, SimEvent, WorldState


def settle_finances_and_insolvency(world: WorldState, config: SimulationConfig) -> list[SimEvent]:
    events: list[SimEvent] = []
    for company_id in sorted(world.companies):
        company = world.companies[company_id]
        revenue = world.accounting.company_revenue.get(company_id, 0.0)
        costs = world.accounting.company_costs.get(company_id, 0.0)
        profit = revenue - costs
        company.cash += profit
        company.last_epoch_revenue = revenue
        company.last_epoch_cost = costs
        company.last_epoch_profit = profit

        if profit < 0:
            company.loss_streak += 1
        else:
            company.loss_streak = 0
        if company.status == CompanyStatus.DISTRESSED:
            company.distress_epochs += 1
        else:
            company.distress_epochs = 0

        if company.anchor and company.cash < config.solvency.anchor_cash_support:
            support = config.solvency.anchor_cash_support - company.cash
            company.cash += support
            world.accounting.company_cash_support[company_id] = support
            events.append(
                SimEvent(
                    epoch=world.epoch,
                    event_type=EventType.SETTLEMENT.value,
                    region_id=company.region_id,
                    entity_id=company_id,
                    payload={
                        "cash_support": round(support, 4),
                        "reason": "anchor_support",
                    },
                )
            )

        prior_status = company.status
        if not company.anchor:
            if (
                company.cash <= config.solvency.inactive_cash_threshold
                or company.loss_streak >= config.solvency.inactive_loss_streak
            ):
                company.status = CompanyStatus.INACTIVE
            elif (
                company.cash <= config.solvency.distress_cash_threshold
                or company.loss_streak >= config.solvency.distress_loss_streak
            ):
                company.status = CompanyStatus.DISTRESSED
            else:
                company.status = CompanyStatus.ACTIVE
        else:
            company.status = CompanyStatus.ACTIVE

        events.append(
            SimEvent(
                epoch=world.epoch,
                event_type=EventType.SETTLEMENT.value,
                region_id=company.region_id,
                entity_id=company_id,
                payload={
                    "revenue": round(revenue, 4),
                    "costs": round(costs, 4),
                    "profit": round(profit, 4),
                    "cash": round(company.cash, 4),
                },
            )
        )
        if company.status != prior_status:
            events.append(
                SimEvent(
                    epoch=world.epoch,
                    event_type=EventType.STATUS.value,
                    region_id=company.region_id,
                    entity_id=company_id,
                    payload={
                        "from": prior_status.value,
                        "to": company.status.value,
                    },
                )
            )
    world.event_log.extend(events)
    return events
