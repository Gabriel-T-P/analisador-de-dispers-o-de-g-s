#!/usr/bin/env python3
"""Inspeciona ROI e máscara em um frame — calibração (a expandir)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from gas_dispersion.config import DEFAULT_CONFIG_PATH, load_config
from gas_dispersion.io.video import iter_frames
from gas_dispersion.pipeline.mask import build_mask
from gas_dispersion.pipeline.roi import crop_roi


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    parser.add_argument("--index", type=int, default=0, help="índice do frame na sequência")
    args = parser.parse_args()

    config = load_config(args.config)
    for i, frame in enumerate(iter_frames(config)):
        if i == args.index:
            roi_frame = crop_roi(frame, config.roi)
            mask = build_mask(roi_frame, config.mask)
            print(f"frame {i}: roi {roi_frame.shape}, máscara {mask.shape}, pixels gás={mask.sum() // 255}")
            return 0
    print(f"índice {args.index} fora da sequência", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())