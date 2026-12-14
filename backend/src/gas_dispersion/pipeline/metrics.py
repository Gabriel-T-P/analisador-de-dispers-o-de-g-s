from __future__ import annotations

import numpy as np

from gas_dispersion.errors import InvalidMetricsError

Mask = np.ndarray


def affected_area_fraction(mask: Mask) -> float:
    """Fração de pixels de gás na máscara (0–1). Máscara vazia de gás → 0."""
    _require_2d(mask)
    if mask.size == 0:
        raise InvalidMetricsError("máscara sem pixels")
    return float((mask > 0).sum()) / float(mask.size)


def affected_cell_fraction(union_affected: np.ndarray) -> float:
    """Fração de células marcadas como afetadas na união temporal (0–1)."""
    if union_affected.ndim != 2:
        raise InvalidMetricsError(f"grade deve ser 2D, obteve shape {union_affected.shape}")
    if union_affected.size == 0:
        raise InvalidMetricsError("grade sem células")
    return float(union_affected.sum()) / float(union_affected.size)


def _require_2d(mask: Mask) -> None:
    if mask.ndim != 2:
        raise InvalidMetricsError(f"máscara deve ser 2D, obteve shape {mask.shape}")