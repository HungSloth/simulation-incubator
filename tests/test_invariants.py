from __future__ import annotations

from sim.models import CompanyStatus


def test_non_negative_invariants_across_history(run_short_simulation):
    result = run_short_simulation(seed=42, epochs=40)

    for epoch_state in result.history:
        for inventory in epoch_state["inventories"].values():
            assert inventory["quantity"] >= 0.0
            assert inventory["average_cost"] >= 0.0

        for labor_pool in epoch_state["labor_pools"].values():
            assert labor_pool["available_hours"] >= 0.0
            assert labor_pool["reserved_hours"] >= 0.0
            assert labor_pool["reserved_hours"] <= labor_pool["available_hours"] + 1e-9
            assert labor_pool["utilization_last_epoch"] >= 0.0

        for offer in epoch_state["offers"].values():
            assert offer["quantity_available"] >= 0.0
            assert offer["quantity_initial"] >= 0.0
            assert offer["quantity_available"] <= offer["quantity_initial"] + 1e-9
            assert offer["price"] >= 0.0

    for company in result.final_state.companies.values():
        assert company.status in {
            CompanyStatus.ACTIVE,
            CompanyStatus.DISTRESSED,
            CompanyStatus.INACTIVE,
        }
