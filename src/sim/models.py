from __future__ import annotations

from dataclasses import asdict, dataclass, field, is_dataclass
from enum import Enum
from typing import Any


class CompanyStatus(str, Enum):
    ACTIVE = "active"
    DISTRESSED = "distressed"
    INACTIVE = "inactive"


class EventType(str, Enum):
    IMPORT = "background_import"
    EXPORT = "background_export"
    BACKFILL = "sector_backfill"
    PRODUCTION = "production_completed"
    SALE = "sale_recorded"
    OFFER = "offer_posted"
    PRICE = "price_updated"
    LABOR = "labor_refreshed"
    SETTLEMENT = "settlement_applied"
    STATUS = "company_status_changed"
    PROCUREMENT = "input_procurement"
    SNAPSHOT = "snapshot_emitted"


@dataclass(slots=True)
class Region:
    id: str
    name: str


@dataclass(slots=True)
class ItemDefinition:
    id: str
    name: str
    category: str
    base_price: float
    essential: bool = False
    attributes: dict[str, float] = field(default_factory=dict)


@dataclass(slots=True)
class RecipeInput:
    item_id: str
    quantity: float


@dataclass(slots=True)
class ProductionRecipe:
    id: str
    facility_type: str
    output_item_id: str
    output_quantity: float
    labor_pool_id: str
    labor_hours: float
    inputs: list[RecipeInput] = field(default_factory=list)
    fixed_cost: float = 0.0


@dataclass(slots=True)
class Facility:
    id: str
    company_id: str
    region_id: str
    facility_type: str
    capacity_per_epoch: int
    operating_cost: float
    labor_pool_id: str
    recipe_ids: list[str] = field(default_factory=list)


@dataclass(slots=True)
class Company:
    id: str
    name: str
    region_id: str
    sector: str
    cash: float
    anchor: bool = False
    backfill_enabled: bool = False
    status: CompanyStatus = CompanyStatus.ACTIVE
    target_margin: float = 0.15
    loss_streak: int = 0
    distress_epochs: int = 0
    preferred_recipe_id: str | None = None
    markup_by_item: dict[str, float] = field(default_factory=dict)
    last_epoch_profit: float = 0.0
    last_epoch_revenue: float = 0.0
    last_epoch_cost: float = 0.0
    last_epoch_units_sold: dict[str, float] = field(default_factory=dict)
    price_memory: dict[str, float] = field(default_factory=dict)


@dataclass(slots=True)
class InventoryBalance:
    owner_id: str
    item_id: str
    quantity: float = 0.0
    average_cost: float = 0.0


@dataclass(slots=True)
class SellOffer:
    id: str
    company_id: str
    facility_id: str
    region_id: str
    item_id: str
    quantity_available: float
    price: float
    attributes: dict[str, float] = field(default_factory=dict)
    quantity_initial: float = 0.0


@dataclass(slots=True)
class ConsumerCohort:
    id: str
    region_id: str
    kind: str
    population: int
    demand_per_epoch: dict[str, float]
    preference_weights: dict[str, float]


@dataclass(slots=True)
class InstitutionalDemand:
    id: str
    region_id: str
    item_id: str
    units_per_epoch: float
    preference_weights: dict[str, float]
    minimum_thresholds: dict[str, float] = field(default_factory=dict)


@dataclass(slots=True)
class LaborPool:
    id: str
    region_id: str
    name: str
    available_hours: float
    base_hours: float
    wage_rate: float
    wage_index: float = 1.0
    utilization_last_epoch: float = 0.0
    reserved_hours: float = 0.0


@dataclass(slots=True)
class BackgroundMarket:
    item_id: str
    region_id: str
    import_price: float
    export_price: float
    min_local_supply: float
    target_inventory: float
    export_cap: float
    import_cap: float = 0.0
    critical: bool = False


@dataclass(slots=True)
class CompanyPlan:
    company_id: str
    facility_id: str
    recipe_id: str
    planned_batches: int
    planned_output: float
    reserved_hours: float
    planned_unit_cost: float
    offer_price: float


@dataclass(slots=True)
class SimEvent:
    epoch: int
    event_type: str
    region_id: str | None
    entity_id: str | None
    payload: dict[str, Any]


@dataclass(slots=True)
class EpochMetrics:
    epoch: int
    bread_avg_price: float
    work_boots_avg_price: float
    bread_fill_rate: float
    work_boots_fill_rate: float
    flour_fill_rate: float
    bread_inventory: float
    work_boots_inventory: float
    flour_inventory: float
    solvent_firms: int
    distressed_firms: int
    inactive_firms: int
    imports_used: float
    exports_used: float
    labor_utilization_avg: float
    bread_units_produced: float
    work_boots_units_produced: float
    flour_units_produced: float
    bread_units_sold: float
    work_boots_units_sold: float
    flour_units_sold: float


@dataclass(slots=True)
class StabilityCheck:
    name: str
    passed: bool
    observed: float
    threshold: float
    direction: str


@dataclass(slots=True)
class EpochAccounting:
    company_revenue: dict[str, float] = field(default_factory=dict)
    company_costs: dict[str, float] = field(default_factory=dict)
    company_cash_support: dict[str, float] = field(default_factory=dict)
    labor_hours_used: dict[str, float] = field(default_factory=dict)
    item_produced: dict[str, float] = field(default_factory=dict)
    item_sold: dict[str, float] = field(default_factory=dict)
    offers_posted: dict[tuple[str, str], float] = field(default_factory=dict)
    sales_by_company_item: dict[tuple[str, str], float] = field(default_factory=dict)
    unmet_demand: dict[str, float] = field(default_factory=dict)
    fulfilled_demand: dict[str, float] = field(default_factory=dict)
    demand_total: dict[str, float] = field(default_factory=dict)
    imports_used: dict[str, float] = field(default_factory=dict)
    exports_used: dict[str, float] = field(default_factory=dict)
    price_observations: dict[str, list[float]] = field(default_factory=dict)
    production_inputs_consumed: dict[str, float] = field(default_factory=dict)
    previous_epoch_shortages: dict[str, int] = field(default_factory=dict)
    price_observations_by_region_item: dict[tuple[str, str], list[float]] = field(default_factory=dict)
    facility_outputs: dict[str, dict[str, float]] = field(default_factory=dict)
    region_sales: dict[tuple[str, str], float] = field(default_factory=dict)
    company_procurements: dict[tuple[str, str], float] = field(default_factory=dict)


@dataclass(slots=True)
class WorldState:
    epoch: int
    regions: dict[str, Region]
    items: dict[str, ItemDefinition]
    recipes: dict[str, ProductionRecipe]
    companies: dict[str, Company]
    facilities: dict[str, Facility]
    inventories: dict[tuple[str, str], InventoryBalance]
    consumer_cohorts: dict[str, ConsumerCohort]
    institutional_demands: dict[str, InstitutionalDemand]
    labor_pools: dict[str, LaborPool]
    background_markets: dict[tuple[str, str], BackgroundMarket]
    offers: dict[str, SellOffer] = field(default_factory=dict)
    planned_operations: dict[str, CompanyPlan] = field(default_factory=dict)
    event_log: list[SimEvent] = field(default_factory=list)
    snapshots: list[dict[str, Any]] = field(default_factory=list)
    shortage_streaks: dict[str, int] = field(default_factory=dict)
    previous_sales_by_company_item: dict[tuple[str, str], float] = field(default_factory=dict)
    previous_offer_quantities: dict[tuple[str, str], float] = field(default_factory=dict)
    last_epoch_prices: dict[tuple[str, str], float] = field(default_factory=dict)
    market_health: dict[tuple[str, str], float] = field(default_factory=dict)
    accounting: EpochAccounting = field(default_factory=EpochAccounting)
    metrics_history: list[EpochMetrics] = field(default_factory=list)

    def inventory_for(self, owner_id: str, item_id: str) -> InventoryBalance:
        key = (owner_id, item_id)
        if key not in self.inventories:
            self.inventories[key] = InventoryBalance(owner_id=owner_id, item_id=item_id)
        return self.inventories[key]

    def reset_accounting(self) -> None:
        self.accounting = EpochAccounting()


@dataclass(slots=True)
class SimulationResult:
    final_state: WorldState
    metrics: list[EpochMetrics]
    events: list[SimEvent]
    snapshots: list[dict[str, Any]]
    stability_report: dict[str, Any]
    history: list[dict[str, Any]] = field(default_factory=list)


def dataclass_to_dict(value: Any) -> Any:
    if is_dataclass(value):
        return {key: dataclass_to_dict(val) for key, val in asdict(value).items()}
    if isinstance(value, dict):
        return {str(key): dataclass_to_dict(val) for key, val in value.items()}
    if isinstance(value, list):
        return [dataclass_to_dict(item) for item in value]
    if isinstance(value, tuple):
        return [dataclass_to_dict(item) for item in value]
    if isinstance(value, Enum):
        return value.value
    return value
