from __future__ import annotations

from statistics import mean

from sim.models import EpochMetrics, StabilityCheck, WorldState, dataclass_to_dict


def build_stability_report(world: WorldState, metrics: list[EpochMetrics]) -> dict[str, object]:
    if not metrics:
        return {
            "passed": False,
            "reason": "no_metrics",
            "summary": {},
            "checks": [],
        }

    bread_fill_rates = [metric.bread_fill_rate for metric in metrics]
    work_boot_fill_rates = [metric.work_boots_fill_rate for metric in metrics]
    flour_fill_rates = [metric.flour_fill_rate for metric in metrics]
    bread_prices = [metric.bread_avg_price for metric in metrics if metric.bread_avg_price > 0]
    boot_prices = [metric.work_boots_avg_price for metric in metrics if metric.work_boots_avg_price > 0]
    active_boot_epochs = sum(
        1
        for metric in metrics
        if metric.work_boots_units_sold > 0 or metric.work_boots_units_produced > 0
    )
    solvent_majority_epochs = sum(
        1
        for metric in metrics
        if metric.solvent_firms
        >= max(1, (metric.solvent_firms + metric.distressed_firms + metric.inactive_firms) // 2)
    )

    checks = [
        StabilityCheck(
            name="bread_fill_rate_mean",
            passed=mean(bread_fill_rates) >= 0.88,
            observed=round(mean(bread_fill_rates), 4),
            threshold=0.88,
            direction=">=",
        ),
        StabilityCheck(
            name="work_boot_fill_rate_mean",
            passed=mean(work_boot_fill_rates) >= 0.55,
            observed=round(mean(work_boot_fill_rates), 4),
            threshold=0.55,
            direction=">=",
        ),
        StabilityCheck(
            name="flour_fill_rate_mean",
            passed=mean(flour_fill_rates) >= 0.75,
            observed=round(mean(flour_fill_rates), 4),
            threshold=0.75,
            direction=">=",
        ),
        StabilityCheck(
            name="active_boot_epochs",
            passed=active_boot_epochs >= max(1, int(len(metrics) * 0.7)),
            observed=float(active_boot_epochs),
            threshold=float(max(1, int(len(metrics) * 0.7))),
            direction=">=",
        ),
        StabilityCheck(
            name="solvent_majority_epochs",
            passed=solvent_majority_epochs >= max(1, int(len(metrics) * 0.9)),
            observed=float(solvent_majority_epochs),
            threshold=float(max(1, int(len(metrics) * 0.9))),
            direction=">=",
        ),
    ]

    summary = {
        "bread_fill_rate_mean": round(mean(bread_fill_rates), 4),
        "work_boots_fill_rate_mean": round(mean(work_boot_fill_rates), 4),
        "flour_fill_rate_mean": round(mean(flour_fill_rates), 4),
        "bread_price_min": round(min(bread_prices) if bread_prices else 0.0, 4),
        "bread_price_max": round(max(bread_prices) if bread_prices else 0.0, 4),
        "work_boots_price_min": round(min(boot_prices) if boot_prices else 0.0, 4),
        "work_boots_price_max": round(max(boot_prices) if boot_prices else 0.0, 4),
        "imports_total": round(sum(metric.imports_used for metric in metrics), 4),
        "exports_total": round(sum(metric.exports_used for metric in metrics), 4),
        "final_active_firms": sum(1 for company in world.companies.values() if company.status.value == "active"),
        "final_distressed_firms": sum(
            1 for company in world.companies.values() if company.status.value == "distressed"
        ),
        "final_inactive_firms": sum(
            1 for company in world.companies.values() if company.status.value == "inactive"
        ),
    }

    return {
        "passed": all(check.passed for check in checks),
        "epochs": len(metrics),
        "summary": summary,
        "checks": [dataclass_to_dict(check) for check in checks],
    }
