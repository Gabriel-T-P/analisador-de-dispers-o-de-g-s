from __future__ import annotations

import numpy as np

from gas_dispersion.errors import InvalidTemporalError
from gas_dispersion.types import GridFrame, TemporalGrid

Mask = np.ndarray

_ALLOWED_MODES = frozenset({"union"})


def temporal_union(frame_masks: list[Mask]) -> Mask:
    """União pixel a pixel: área afetada em qualquer frame."""
    if not frame_masks:
        raise InvalidTemporalError("lista de máscaras vazia")

    reference = frame_masks[0]
    if reference.ndim != 2:
        raise InvalidTemporalError(f"máscara deve ser 2D, obteve shape {reference.shape}")

    gas = reference > 0
    for mask in frame_masks[1:]:
        if mask.shape != reference.shape:
            raise InvalidTemporalError(
                f"shapes incompatíveis: {reference.shape} vs {mask.shape}"
            )
        if mask.ndim != 2:
            raise InvalidTemporalError(f"máscara deve ser 2D, obteve shape {mask.shape}")
        gas |= mask > 0

    return gas.astype(np.uint8) * 255


def aggregate_temporal_grids(
    frames: list[GridFrame],
    *,
    mode: str = "union",
) -> TemporalGrid:
    """Agrega grades frame a frame (modo ``union`` na fase 1)."""
    normalized_mode = mode.lower()
    if normalized_mode not in _ALLOWED_MODES:
        raise InvalidTemporalError(
            f"temporal.mode não suportado: {mode!r} (suportados: {sorted(_ALLOWED_MODES)})"
        )
    if not frames:
        raise InvalidTemporalError("lista de grades vazia")

    k = frames[0].k
    shape = frames[0].affected.shape
    _assert_grid_shape(frames[0], k, shape)

    frame_count = len(frames)
    union_affected = np.zeros(shape, dtype=bool)
    exposure_count = np.zeros(shape, dtype=np.int32)
    peak_occupancy = np.zeros(shape, dtype=np.float32)

    for grid in frames:
        _assert_grid_shape(grid, k, shape)
        union_affected |= grid.affected
        exposure_count += grid.affected.astype(np.int32)
        np.maximum(peak_occupancy, grid.occupancy, out=peak_occupancy)

    exposure = exposure_count.astype(np.float32) / frame_count
    return TemporalGrid(
        k=k,
        frame_count=frame_count,
        union_affected=union_affected,
        exposure=exposure,
        peak_occupancy=peak_occupancy,
    )


def _assert_grid_shape(grid: GridFrame, k: int, shape: tuple[int, ...]) -> None:
    if grid.k != k or grid.affected.shape != shape or grid.occupancy.shape != shape:
        raise InvalidTemporalError(
            f"grades incompatíveis: esperado k={k} shape={shape}, "
            f"obteve k={grid.k} affected={grid.affected.shape}"
        )