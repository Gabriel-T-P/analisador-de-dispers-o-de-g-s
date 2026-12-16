from __future__ import annotations

import json

import cv2
import numpy as np

from gas_dispersion.errors import InvalidTemporalError
from gas_dispersion.io.video import iter_frames
from gas_dispersion.pipeline.grid import expand_grid_to_mask, partition_grid
from gas_dispersion.pipeline.mask import build_mask
from gas_dispersion.pipeline.metrics import affected_area_fraction, affected_cell_fraction
from gas_dispersion.pipeline.roi import crop_roi
from gas_dispersion.pipeline.temporal import aggregate_temporal_grids, temporal_union
from gas_dispersion.types import AnalysisResult, AppConfig, GridFrame


def run_analysis(
    config: AppConfig,
    *,
    frame_limit: int | None = None,
    write_outputs: bool = True,
) -> AnalysisResult:
    """ROI → máscara → grade → união temporal → métricas; grava saídas no ``output_dir``."""
    if frame_limit is not None and frame_limit < 1:
        raise ValueError("frame_limit deve ser ≥ 1 quando informado")

    frame_masks: list[np.ndarray] = []
    grid_frames: list[GridFrame] = []

    for index, frame in enumerate(iter_frames(config)):
        if frame_limit is not None and index >= frame_limit:
            break
        roi = crop_roi(frame, config.roi)
        mask = build_mask(roi, config.mask)
        frame_masks.append(mask)
        grid_frames.append(partition_grid(mask, config.grid.k))

    if not frame_masks:
        raise InvalidTemporalError("nenhum frame processado")

    union_mask = temporal_union(frame_masks)
    temporal_grid = aggregate_temporal_grids(
        grid_frames, mode=config.temporal.mode
    )
    area_fraction = affected_area_fraction(union_mask)
    cell_fraction = affected_cell_fraction(temporal_grid.union_affected)

    result = AnalysisResult(
        frame_count=len(frame_masks),
        union_mask=union_mask,
        temporal_grid=temporal_grid,
        affected_area_fraction=area_fraction,
        affected_cell_fraction=cell_fraction,
    )

    if write_outputs:
        _write_outputs(config, result)

    return result


def _write_outputs(config: AppConfig, result: AnalysisResult) -> None:
    out_dir = config.output_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    height, width = result.union_mask.shape
    k = result.temporal_grid.k

    cv2.imwrite(str(out_dir / "union_mask.png"), result.union_mask)

    union_cells = expand_grid_to_mask(
        result.temporal_grid.union_affected.astype(np.float32),
        k,
        height,
        width,
    )
    cv2.imwrite(str(out_dir / "grid_union.png"), (union_cells * 255).astype(np.uint8))

    exposure_img = expand_grid_to_mask(result.temporal_grid.exposure, k, height, width)
    cv2.imwrite(str(out_dir / "grid_exposure.png"), (exposure_img * 255).astype(np.uint8))

    peak_img = expand_grid_to_mask(result.temporal_grid.peak_occupancy, k, height, width)
    cv2.imwrite(str(out_dir / "grid_peak_occupancy.png"), (peak_img * 255).astype(np.uint8))

    union_on_grid = partition_grid(result.union_mask, k)
    grid_cells = {
        "version": 1,
        "grid_k": k,
        "frame_count": result.temporal_grid.frame_count,
        "rows": int(result.temporal_grid.exposure.shape[0]),
        "cols": int(result.temporal_grid.exposure.shape[1]),
        "descriptions": {
            "exposure": (
                "Fração dos frames em que a célula apresentou ≥1 pixel de gás (0–1)."
            ),
            "union_cell_fraction": (
                "Fração dos pixels da célula marcados na máscara de união temporal (0–1)."
            ),
        },
        "exposure": result.temporal_grid.exposure.tolist(),
        "union_cell_fraction": union_on_grid.occupancy.tolist(),
    }
    cells_path = out_dir / "grid_cells.json"
    cells_path.write_text(json.dumps(grid_cells, indent=2) + "\n", encoding="utf-8")

    metrics = {
        "frame_count": result.frame_count,
        "fps": config.fps,
        "grid_k": k,
        "temporal_mode": config.temporal.mode,
        "affected_area_fraction": result.affected_area_fraction,
        "affected_cell_fraction": result.affected_cell_fraction,
        "roi_pixels": int(height * width),
        "grid_shape": list(result.temporal_grid.union_affected.shape),
    }
    path = out_dir / "metrics.json"
    path.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")