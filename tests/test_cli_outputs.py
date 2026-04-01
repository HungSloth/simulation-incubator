from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path


def test_cli_writes_expected_outputs(tmp_path: Path):
    output_dir = tmp_path / "cli_run"
    env = {"PYTHONPATH": "src"}
    completed = subprocess.run(
        [
            sys.executable,
            "-m",
            "sim.cli",
            "run",
            "--seed",
            "42",
            "--epochs",
            "15",
            "--output-dir",
            str(output_dir),
        ],
        cwd="/workspace",
        env=env,
        check=True,
        capture_output=True,
        text=True,
    )

    assert "Completed 15 epochs" in completed.stdout
    assert (output_dir / "metrics.csv").exists()
    assert (output_dir / "events.jsonl").exists()
    assert (output_dir / "final_snapshot.json").exists()
    assert (output_dir / "stability_report.json").exists()
    assert (output_dir / "snapshots").exists()

    with (output_dir / "metrics.csv").open("r", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 15

    with (output_dir / "stability_report.json").open("r", encoding="utf-8") as handle:
        report = json.load(handle)
    assert "passed" in report
