from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Iterable

from sim.models import EpochMetrics, SimEvent, SimulationResult, StabilityCheck, dataclass_to_dict


def ensure_output_dirs(output_dir: str | Path) -> tuple[Path, Path]:
    root = Path(output_dir)
    snapshots_dir = root / "snapshots"
    root.mkdir(parents=True, exist_ok=True)
    snapshots_dir.mkdir(parents=True, exist_ok=True)
    return root, snapshots_dir


def write_metrics_csv(path: str | Path, metrics: Iterable[EpochMetrics]) -> None:
    metrics_list = list(metrics)
    fieldnames = list(dataclass_to_dict(metrics_list[0]).keys()) if metrics_list else [
        "epoch",
        "bread_avg_price",
        "work_boots_avg_price",
    ]
    with Path(path).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for metric in metrics_list:
            writer.writerow(dataclass_to_dict(metric))


def write_events_jsonl(path: str | Path, events: Iterable[SimEvent]) -> None:
    with Path(path).open("w", encoding="utf-8") as handle:
        for event in events:
            handle.write(json.dumps(dataclass_to_dict(event), sort_keys=True))
            handle.write("\n")


def write_snapshot(path: str | Path, snapshot: dict) -> None:
    with Path(path).open("w", encoding="utf-8") as handle:
        json.dump(snapshot, handle, indent=2, sort_keys=True)


def write_stability_report(path: str | Path, report: dict) -> None:
    serializable = dict(report)
    checks = serializable.get("checks")
    if checks is not None:
        serializable["checks"] = [
            dataclass_to_dict(check) if isinstance(check, StabilityCheck) else check for check in checks
        ]
    with Path(path).open("w", encoding="utf-8") as handle:
        json.dump(serializable, handle, indent=2, sort_keys=True)


def write_simulation_outputs(result: SimulationResult, output_dir: str | Path) -> Path:
    root, snapshots_dir = ensure_output_dirs(output_dir)
    write_metrics_csv(root / "metrics.csv", result.metrics)
    write_events_jsonl(root / "events.jsonl", result.events)
    for snapshot in result.snapshots:
        epoch = int(snapshot.get("epoch", 0))
        write_snapshot(snapshots_dir / f"epoch_{epoch:04d}.json", snapshot)
    if result.snapshots:
        write_snapshot(root / "final_snapshot.json", result.snapshots[-1])
    else:
        write_snapshot(root / "final_snapshot.json", {})
    write_stability_report(root / "stability_report.json", result.stability_report)
    return root
