#!/usr/bin/env python3
"""Calibração interativa de ROI e máscara + previews em disco."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import cv2
import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from gas_dispersion.config import DEFAULT_CONFIG_PATH, load_config
from gas_dispersion.io.video import iter_frames
from gas_dispersion.pipeline.mask import build_mask
from gas_dispersion.pipeline.roi import crop_roi
from gas_dispersion.types import MaskSpec, RoiSpec


def _load_frame(config_path: Path, index: int) -> np.ndarray:
    config = load_config(config_path)
    for i, frame in enumerate(iter_frames(config)):
        if i == index:
            return frame
    raise SystemExit(f"índice {index} fora da sequência")


def _write_yaml_block(config_path: Path, updates: dict) -> None:
    data = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    for key, value in updates.items():
        data[key] = value
    config_path.write_text(
        yaml.dump(data, allow_unicode=True, sort_keys=False, default_flow_style=None),
        encoding="utf-8",
    )
    print(f"gravado: {config_path}")


def _overlay(roi_bgr: np.ndarray, mask: np.ndarray) -> np.ndarray:
    vis = roi_bgr.copy()
    vis[mask > 0] = (0, 0, 255)
    return cv2.addWeighted(roi_bgr, 0.65, vis, 0.35, 0)


def cmd_roi(args: argparse.Namespace) -> int:
    frame = _load_frame(args.config, args.index)
    print("Arraste o ROI; Enter confirma, Esc cancela.")
    rect = cv2.selectROI("ROI", frame, showCrosshair=True, fromCenter=False)
    cv2.destroyAllWindows()
    if rect == (0, 0, 0, 0):
        print("cancelado")
        return 1
    x, y, w, h = (int(v) for v in rect)
    roi = {"x": x, "y": y, "width": w, "height": h}
    print("roi:")
    for k, v in roi.items():
        print(f"  {k}: {v}")
    if args.write:
        _write_yaml_block(args.config, {"roi": roi})
    return 0


def _mask_from_blue_params(
    blue_min: int, red_max: int, green_max: int, min_sat: int
) -> MaskSpec:
    return MaskSpec(
        method="exclude_background_blue",
        blue_min=blue_min,
        red_max=red_max,
        green_max=green_max,
        min_saturation=min_sat,
    )


def cmd_mask(args: argparse.Namespace) -> int:
    config = load_config(args.config)
    frame = _load_frame(args.config, args.index)
    roi_frame = crop_roi(frame, config.roi)

    if config.mask.method != "exclude_background_blue":
        raise SystemExit("use mask.method: exclude_background_blue no YAML, ou mask-hsv")

    state = {
        "blue_min": config.mask.blue_min or 190,
        "red_max": config.mask.red_max or 70,
        "green_max": config.mask.green_max or 70,
        "min_sat": config.mask.min_saturation or 35,
    }

    window = "mask"
    cv2.namedWindow(window)

    def on_change(_: int) -> None:
        pass

    cv2.createTrackbar("blue_min", window, state["blue_min"], 255, on_change)
    cv2.createTrackbar("red_max", window, state["red_max"], 255, on_change)
    cv2.createTrackbar("green_max", window, state["green_max"], 255, on_change)
    cv2.createTrackbar("min_sat", window, state["min_sat"], 255, on_change)

    print("Ajuste trackbars; s=preview disco, Enter=YAML, w=gravar config, Esc=sair")
    while True:
        state["blue_min"] = cv2.getTrackbarPos("blue_min", window)
        state["red_max"] = cv2.getTrackbarPos("red_max", window)
        state["green_max"] = cv2.getTrackbarPos("green_max", window)
        state["min_sat"] = cv2.getTrackbarPos("min_sat", window)
        spec = _mask_from_blue_params(
            blue_min=state["blue_min"],
            red_max=state["red_max"],
            green_max=state["green_max"],
            min_sat=state["min_sat"],
        )
        mask = build_mask(roi_frame, spec)
        vis = _overlay(roi_frame, mask)
        cv2.imshow(window, vis)
        key = cv2.waitKey(30) & 0xFF
        if key == 27:
            break
        if key == ord("s"):
            out = Path(__file__).resolve().parents[1] / "out/calibration"
            out.mkdir(parents=True, exist_ok=True)
            path = out / f"mask_tune_{args.index}.png"
            cv2.imwrite(str(path), vis)
            print(path)
        if key in (13, 10):
            print("mask:")
            print("  method: exclude_background_blue")
            for k, v in state.items():
                yaml_key = "min_saturation" if k == "min_sat" else k
                print(f"  {yaml_key}: {v}")
        if key == ord("w") and args.write:
            _write_yaml_block(
                args.config,
                {
                    "mask": {
                        "method": "exclude_background_blue",
                        "blue_min": state["blue_min"],
                        "red_max": state["red_max"],
                        "green_max": state["green_max"],
                        "min_saturation": state["min_sat"],
                    }
                },
            )

    cv2.destroyAllWindows()
    return 0


def cmd_preview(args: argparse.Namespace) -> int:
    config = load_config(args.config)
    out = Path(__file__).resolve().parents[1] / "out/calibration"
    out.mkdir(parents=True, exist_ok=True)
    indices = [int(x) for x in args.indices.split(",")]

    for i, frame in enumerate(iter_frames(config)):
        if i not in indices:
            continue
        roi_frame = crop_roi(frame, config.roi)
        mask = build_mask(roi_frame, config.mask)
        vis = _overlay(roi_frame, mask)
        path = out / f"frame_{i:03d}_overlay.png"
        cv2.imwrite(str(path), vis)
        px = int(mask.sum() // 255)
        print(f"{path.name} gas_pixels={px}")

    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Calibração ROI / máscara")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    parser.add_argument("--write", action="store_true", help="atualizar YAML")
    parser.add_argument("--index", type=int, default=50)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_roi = sub.add_parser("roi", help="selecionar ROI com mouse")
    p_roi.set_defaults(func=cmd_roi)

    p_mask = sub.add_parser("mask", help="ajustar exclude_background_blue")
    p_mask.set_defaults(func=cmd_mask)

    p_prev = sub.add_parser("preview", help="salvar overlays sem GUI")
    p_prev.add_argument("--indices", default="0,50,80,111")
    p_prev.set_defaults(func=cmd_preview)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())