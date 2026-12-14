from __future__ import annotations

import numpy as np

from gas_dispersion.errors import InvalidRoiError
from gas_dispersion.types import RoiSpec

Frame = np.ndarray


def crop_roi(frame: Frame, roi: RoiSpec) -> Frame:
    h, w = frame.shape[:2]
    x2 = roi.x + roi.width
    y2 = roi.y + roi.height
    if roi.x >= w or roi.y >= h or x2 > w or y2 > h:
        raise InvalidRoiError(
            f"ROI ({roi.x}, {roi.y}, {roi.width}, {roi.height}) excede o frame {w}×{h}"
        )
    return frame[roi.y : y2, roi.x : x2].copy()