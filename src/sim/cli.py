from __future__ import annotations

import argparse
from pathlib import Path

from sim.config import DEFAULT_CONFIG, SimulationConfig
from sim.engine import run_simulation
from sim.io import write_simulation_outputs
from sim.seed import load_world


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the simulation incubator prototype.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run", help="Run a seeded simulation")
    run_parser.add_argument("--seed", type=int, default=DEFAULT_CONFIG.seed)
    run_parser.add_argument("--epochs", type=int, default=DEFAULT_CONFIG.epochs)
    run_parser.add_argument("--seed-path", default=DEFAULT_CONFIG.seed_path)
    run_parser.add_argument("--output-dir", default=DEFAULT_CONFIG.output_dir)
    run_parser.add_argument("--snapshot-cadence", type=int, default=DEFAULT_CONFIG.snapshot.cadence)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command != "run":
        parser.error(f"Unsupported command: {args.command}")

    config = SimulationConfig(
        seed=args.seed,
        epochs=args.epochs,
        seed_path=args.seed_path,
        output_dir=args.output_dir,
    )
    config.snapshot.cadence = args.snapshot_cadence

    world = load_world(config.seed_path)
    result = run_simulation(world, config)
    output_dir = write_simulation_outputs(result, Path(config.output_dir))

    bread_fill = result.stability_report["summary"]["bread_fill_rate_mean"]
    boots_fill = result.stability_report["summary"]["work_boots_fill_rate_mean"]
    print(
        f"Completed {config.epochs} epochs with seed {config.seed}. "
        f"Bread fill={bread_fill:.3f}, work boots fill={boots_fill:.3f}. "
        f"Outputs written to {output_dir}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
