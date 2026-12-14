import numpy as np
import pytest

from gas_dispersion.errors import InvalidRoiError
from gas_dispersion.pipeline.roi import crop_roi
from gas_dispersion.types import RoiSpec


def test_crop_roi_ok():
    frame = np.zeros((100, 200, 3), dtype=np.uint8)
    out = crop_roi(frame, RoiSpec(x=10, y=20, width=50, height=30))
    assert out.shape == (30, 50, 3)


def test_crop_roi_out_of_bounds():
    frame = np.zeros((50, 50, 3), dtype=np.uint8)
    with pytest.raises(InvalidRoiError):
        crop_roi(frame, RoiSpec(x=0, y=0, width=51, height=10))