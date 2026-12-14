#!/usr/bin/env python3
"""CLI fino: valida config e (futuro) dispara run_analysis."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from gas_dispersion.config import DEFAULT_CONFIG_PATH, load_config
from gas_dispersion.run import run_analysis


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Pipeline de dispersão de gás")
    parser.add_argument(
        "--config",
        type=Path,
        default=DEFAULT_CONFIG_PATH,
        help="YAML de configuração (padrão: backend/configs/default.yaml)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("validate", help="carrega e valida o YAML")

    run_parser = sub.add_parser("run", help="executa o pipeline e grava saídas")
    run_parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="processa no máximo N frames (debug)",
    )

    args = parser.parse_args(argv)

    if args.command == "validate":
        config = load_config(args.config)
        source = config.video_path or config.frames_glob
        print(f"config ok: {args.config}")
        print(f"  entrada: {source}")
        print(f"  grid.k: {config.grid.k}")
        print(f"  saída: {config.output_dir}")
        return 0

    if args.command == "run":
        config = load_config(args.config)
        result = run_analysis(config, frame_limit=args.limit)
        print(f"frames: {result.frame_count}")
        print(f"área afetada (pixels): {result.affected_area_fraction:.4%}")
        print(f"área afetada (células): {result.affected_cell_fraction:.4%}")
        print(f"saídas: {config.output_dir}")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())