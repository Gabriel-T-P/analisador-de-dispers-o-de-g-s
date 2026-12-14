import numpy as np
import pytest

from gas_dispersion.errors import InvalidTemporalError
from gas_dispersion.pipeline.temporal import aggregate_temporal_grids, temporal_union
from gas_dispersion.types import GridFrame


def test_temporal_union_empty():
    with pytest.raises(InvalidTemporalError, match="máscaras vazia"):
        temporal_union([])


def test_temporal_union_two_frames():
    a = np.zeros((4, 4), dtype=np.uint8)
    a[0, 0] = 255
    b = np.zeros((4, 4), dtype=np.uint8)
    b[3, 3] = 255
    out = temporal_union([a, b])
    assert out.shape == (4, 4)
    assert out.dtype == np.uint8
    assert out[0, 0] == 255
    assert out[3, 3] == 255
    assert int(out.sum()) == 2 * 255


def test_temporal_union_shape_mismatch():
    a = np.zeros((4, 4), dtype=np.uint8)
    b = np.zeros((5, 4), dtype=np.uint8)
    with pytest.raises(InvalidTemporalError, match="incompatíveis"):
        temporal_union([a, b])


def _grid(
    affected: list[list[bool]], occupancy: list[list[float]], *, k: int = 8
) -> GridFrame:
    return GridFrame(
        k=k,
        affected=np.array(affected, dtype=bool),
        occupancy=np.array(occupancy, dtype=np.float32),
    )


def test_aggregate_temporal_grids_exposure_and_peak():
    g0 = _grid([[True, False], [False, False]], [[0.5, 0.0], [0.0, 0.0]])
    g1 = _grid([[False, True], [False, False]], [[0.0, 0.25], [0.0, 0.0]])
    g2 = _grid([[True, False], [False, False]], [[1.0, 0.0], [0.0, 0.0]])
    result = aggregate_temporal_grids([g0, g1, g2], mode="union")

    assert result.frame_count == 3
    assert result.union_affected[0, 0]
    assert result.union_affected[0, 1]
    assert result.exposure[0, 0] == pytest.approx(2 / 3)
    assert result.exposure[0, 1] == pytest.approx(1 / 3)
    assert result.peak_occupancy[0, 0] == pytest.approx(1.0)
    assert result.peak_occupancy[0, 1] == pytest.approx(0.25)


def test_aggregate_temporal_grids_incompatible():
    g0 = _grid([[True]], [[1.0]])
    g1 = GridFrame(
        k=8,
        affected=np.array([[True, False]], dtype=bool),
        occupancy=np.array([[0.5, 0.0]], dtype=np.float32),
    )
    with pytest.raises(InvalidTemporalError, match="incompatíveis"):
        aggregate_temporal_grids([g0, g1])


def test_aggregate_temporal_grids_unsupported_mode():
    g = _grid([[True]], [[1.0]])
    with pytest.raises(InvalidTemporalError, match="não suportado"):
        aggregate_temporal_grids([g], mode="mean")