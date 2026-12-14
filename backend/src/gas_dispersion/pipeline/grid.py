from __future__ import annotations

import numpy as np

from gas_dispersion.errors import InvalidGridError
from gas_dispersion.types import GridFrame

Mask = np.ndarray

_K_MIN = 8
_K_MAX = 42


def partition_grid(mask: Mask, k: int) -> GridFrame:
    """Divide a máscara em células K×K.

    Fase 1: ``affected`` é verdadeiro se houver ≥1 pixel de gás na célula.
    ``occupancy`` é a fração de pixels de gás na área real da célula; nas
    bordas do ROI a célula pode ser menor que K×K.
    """
    _validate_inputs(mask, k)
    gas = mask > 0
    height, width = gas.shape
    row_count = (height + k - 1) // k
    col_count = (width + k - 1) // k
    affected = np.zeros((row_count, col_count), dtype=bool)
    occupancy = np.zeros((row_count, col_count), dtype=np.float32)

    for row in range(row_count):
        y0 = row * k
        y1 = min(y0 + k, height)
        for col in range(col_count):
            x0 = col * k
            x1 = min(x0 + k, width)
            block = gas[y0:y1, x0:x1]
            gas_count = int(block.sum())
            area = block.size
            occupancy[row, col] = (gas_count / area) if area else 0.0
            affected[row, col] = gas_count > 0

    return GridFrame(k=k, affected=affected, occupancy=occupancy)


def expand_grid_to_mask(
    cell_values: np.ndarray,
    k: int,
    mask_height: int,
    mask_width: int,
) -> np.ndarray:
    """Repete cada célula sobre seu bloco K×K (útil para PNG alinhado ao ROI)."""
    if cell_values.ndim != 2:
        raise InvalidGridError(f"grade deve ser 2D, obteve shape {cell_values.shape}")
    row_count, col_count = cell_values.shape
    out = np.zeros((mask_height, mask_width), dtype=np.float32)
    for row in range(row_count):
        y0 = row * k
        y1 = min(y0 + k, mask_height)
        for col in range(col_count):
            x0 = col * k
            x1 = min(x0 + k, mask_width)
            out[y0:y1, x0:x1] = cell_values[row, col]
    return out


def _validate_inputs(mask: Mask, k: int) -> None:
    if k < _K_MIN or k > _K_MAX:
        raise InvalidGridError(f"K deve estar em [{_K_MIN}, {_K_MAX}], obteve {k}")
    if mask.ndim != 2:
        raise InvalidGridError(f"máscara deve ser 2D, obteve shape {mask.shape}")
    if mask.shape[0] == 0 or mask.shape[1] == 0:
        raise InvalidGridError("máscara vazia não pode ser particionada")