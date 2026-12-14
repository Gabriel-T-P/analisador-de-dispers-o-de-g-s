import numpy as np
import pytest

from gas_dispersion.errors import InvalidMetricsError
from gas_dispersion.pipeline.metrics import affected_area_fraction, affected_cell_fraction


def test_affected_area_fraction_half():
    mask = np.zeros((4, 4), dtype=np.uint8)
    mask[:2, :] = 255
    assert affected_area_fraction(mask) == pytest.approx(0.5)


def test_affected_area_fraction_empty_gas():
    mask = np.zeros((8, 8), dtype=np.uint8)
    assert affected_area_fraction(mask) == 0.0


def test_affected_cell_fraction():
    cells = np.array([[True, False], [True, True]], dtype=bool)
    assert affected_cell_fraction(cells) == pytest.approx(0.75)


def test_affected_area_fraction_invalid_ndim():
    mask = np.zeros((4, 4, 1), dtype=np.uint8)
    with pytest.raises(InvalidMetricsError, match="2D"):
        affected_area_fraction(mask)