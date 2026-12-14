from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np


@dataclass(frozen=True, slots=True)
class RoiSpec:
    x: int
    y: int
    width: int
    height: int


@dataclass(frozen=True, slots=True)
class MaskSpec:
    """Segmentação no falso-colorido. method: hsv_range | exclude_background_blue."""

    method: str
    colorspace: str | None = None
    lower: tuple[int, int, int] | None = None
    upper: tuple[int, int, int] | None = None
    blue_min: int | None = None
    red_max: int | None = None
    green_max: int | None = None
    min_saturation: int | None = None


@dataclass(frozen=True, slots=True)
class GridSpec:
    k: int


@dataclass(frozen=True, slots=True)
class GridFrame:
    """Agregação por células K×K de uma máscara binária (mesmo frame)."""

    k: int
    affected: np.ndarray
    occupancy: np.ndarray


@dataclass(frozen=True, slots=True)
class TemporalSpec:
    mode: str


@dataclass(frozen=True, slots=True)
class TemporalGrid:
    """Agregação temporal de ``GridFrame`` (vários instantes)."""

    k: int
    frame_count: int
    union_affected: np.ndarray
    exposure: np.ndarray
    peak_occupancy: np.ndarray


@dataclass(frozen=True, slots=True)
class AnalysisResult:
    frame_count: int
    union_mask: np.ndarray
    temporal_grid: TemporalGrid
    affected_area_fraction: float
    affected_cell_fraction: float


@dataclass(frozen=True, slots=True)
class AppConfig:
    fps: int
    roi: RoiSpec
    mask: MaskSpec
    grid: GridSpec
    temporal: TemporalSpec
    output_dir: Path
    video_path: Path | None
    frames_glob: str | None