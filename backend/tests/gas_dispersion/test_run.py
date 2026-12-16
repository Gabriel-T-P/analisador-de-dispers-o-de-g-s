import json
from dataclasses import replace
from pathlib import Path

import cv2
import numpy as np

from gas_dispersion.config import load_config
from gas_dispersion.run import run_analysis
from gas_dispersion.types import AppConfig, GridSpec, MaskSpec, RoiSpec, TemporalSpec


def _synthetic_config(frames_dir: Path, output_dir: Path) -> AppConfig:
    for idx in range(3):
        frame = np.zeros((40, 40, 3), dtype=np.uint8)
        frame[:, :] = (220, 40, 40)
        if idx >= 1:
            frame[10:20, 10:20] = (40, 200, 40)
        cv2.imwrite(str(frames_dir / f"frame_{idx:03d}.png"), frame)

    return AppConfig(
        fps=30,
        roi=RoiSpec(x=0, y=0, width=40, height=40),
        mask=MaskSpec(
            method="exclude_background_blue",
            blue_min=200,
            red_max=70,
            green_max=70,
            min_saturation=35,
        ),
        grid=GridSpec(k=8),
        temporal=TemporalSpec(mode="union"),
        output_dir=output_dir,
        video_path=None,
        frames_glob=str(frames_dir / "frame_*.png"),
    )


def test_run_analysis_writes_artifacts(tmp_path: Path):
    frames_dir = tmp_path / "frames"
    frames_dir.mkdir()
    out_dir = tmp_path / "out"
    config = _synthetic_config(frames_dir, out_dir)

    result = run_analysis(config, frame_limit=3, write_outputs=True)

    assert result.frame_count == 3
    assert result.affected_area_fraction > 0.0
    assert result.affected_cell_fraction > 0.0
    assert (out_dir / "union_mask.png").is_file()
    assert (out_dir / "grid_exposure.png").is_file()
    cells = json.loads((out_dir / "grid_cells.json").read_text(encoding="utf-8"))
    assert cells["version"] == 1
    assert cells["grid_k"] == 8
    assert len(cells["exposure"]) == cells["rows"]
    assert len(cells["exposure"][0]) == cells["cols"]
    assert len(cells["union_cell_fraction"]) == cells["rows"]
    assert len(cells["union_cell_fraction"][0]) == cells["cols"]
    metrics = json.loads((out_dir / "metrics.json").read_text(encoding="utf-8"))
    assert metrics["frame_count"] == 3
    assert metrics["grid_k"] == 8


def test_run_analysis_limit_one(tmp_path: Path):
    frames_dir = tmp_path / "frames"
    frames_dir.mkdir()
    config = _synthetic_config(frames_dir, tmp_path / "out2")
    result = run_analysis(config, frame_limit=1, write_outputs=False)
    assert result.frame_count == 1


def test_run_on_default_config_limited(tmp_path: Path):
    from gas_dispersion.config import DEFAULT_CONFIG_PATH

    cfg = load_config(DEFAULT_CONFIG_PATH)
    out = tmp_path / "pipeline_out"
    cfg = replace(cfg, output_dir=out)
    result = run_analysis(cfg, frame_limit=5, write_outputs=True)
    assert result.frame_count == 5
    assert (out / "metrics.json").is_file()