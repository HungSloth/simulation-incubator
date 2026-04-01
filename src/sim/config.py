from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class PriceAdjustmentConfig:
    max_increase_pct: float = 0.08
    max_decrease_pct: float = 0.08
    tight_inventory_ratio: float = 0.35
    excess_inventory_ratio: float = 1.8
    strong_sell_through: float = 0.8
    weak_sell_through: float = 0.35


@dataclass(slots=True)
class StabilizerConfig:
    shortage_fill_threshold: float = 0.92
    oversupply_inventory_days: float = 3.0
    import_markup: float = 1.15
    export_discount: float = 0.85
    backfill_shortage_epochs: int = 3
    max_import_share: float = 0.35
    max_export_share: float = 0.30


@dataclass(slots=True)
class SolvencyConfig:
    distress_cash_threshold: float = -250.0
    inactive_cash_threshold: float = -1_500.0
    distress_loss_streak: int = 4
    inactive_loss_streak: int = 8
    anchor_cash_support: float = 400.0


@dataclass(slots=True)
class DemandConfig:
    bread_price_weight: float = 1.0
    bread_reliability_weight: float = 0.35
    bread_availability_bonus: float = 0.08
    household_boot_price_weight: float = 0.60
    household_boot_durability_weight: float = 0.45
    household_boot_style_weight: float = 0.20
    household_boot_reliability_weight: float = 0.25
    institutional_boot_price_weight: float = 0.55
    institutional_boot_durability_weight: float = 0.55
    institutional_boot_safety_weight: float = 0.75
    institutional_boot_reliability_weight: float = 0.35
    institutional_boot_min_safety: float = 55.0
    institutional_boot_min_reliability: float = 50.0


@dataclass(slots=True)
class LaborConfig:
    wage_pressure_sensitivity: float = 0.18
    wage_floor: float = 0.85
    wage_ceiling: float = 1.40
    recovery_rate: float = 0.35


@dataclass(slots=True)
class SnapshotConfig:
    cadence: int = 25
    include_epoch_snapshots: bool = True


@dataclass(slots=True)
class SimulationConfig:
    seed: int = 42
    epochs: int = 300
    seed_path: str = "data/seeds/world_v1.json"
    output_dir: str = "data/outputs/latest"
    snapshot: SnapshotConfig = field(default_factory=SnapshotConfig)
    price_adjustment: PriceAdjustmentConfig = field(default_factory=PriceAdjustmentConfig)
    stabilizer: StabilizerConfig = field(default_factory=StabilizerConfig)
    solvency: SolvencyConfig = field(default_factory=SolvencyConfig)
    demand: DemandConfig = field(default_factory=DemandConfig)
    labor: LaborConfig = field(default_factory=LaborConfig)
    enable_event_log: bool = True
    enable_metrics: bool = True


DEFAULT_CONFIG = SimulationConfig()
