import numpy as np

from gas_dispersion.pipeline.mask import build_mask
from gas_dispersion.types import MaskSpec


def test_exclude_background_blue():
    frame = np.zeros((4, 4, 3), dtype=np.uint8)
    frame[:, :] = (228, 24, 24)
    frame[1:3, 1:3] = (72, 144, 180)
    spec = MaskSpec(
        method="exclude_background_blue",
        blue_min=190,
        red_max=70,
        green_max=70,
        min_saturation=30,
    )
    mask = build_mask(frame, spec)
    assert mask[2, 2] == 255
    assert mask[0, 0] == 0