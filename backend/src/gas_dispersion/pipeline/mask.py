from __future__ import annotations

import cv2
import numpy as np

from gas_dispersion.errors import ConfigurationError
from gas_dispersion.types import MaskSpec

Frame = np.ndarray
Mask = np.ndarray


def build_mask(frame_bgr: Frame, spec: MaskSpec) -> Mask:
    if spec.method == "hsv_range":
        return _mask_hsv_range(frame_bgr, spec)
    if spec.method == "exclude_background_blue":
        return _mask_exclude_background_blue(frame_bgr, spec)
    raise ConfigurationError(f"mask.method não suportado: {spec.method}")


def _mask_hsv_range(frame_bgr: Frame, spec: MaskSpec) -> Mask:
    if spec.colorspace is None or spec.lower is None or spec.upper is None:
        raise ConfigurationError("máscara hsv_range incompleta")

    if spec.colorspace == "hsv":
        converted = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)
    elif spec.colorspace == "rgb":
        converted = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
    else:
        raise ConfigurationError(f"colorspace não suportado: {spec.colorspace}")

    lower = np.array(spec.lower, dtype=np.uint8)
    upper = np.array(spec.upper, dtype=np.uint8)
    return cv2.inRange(converted, lower, upper)


def _mask_exclude_background_blue(frame_bgr: Frame, spec: MaskSpec) -> Mask:
    """Gás = pixels que não são o azul baixo-concentração do falso-colorido (BGR)."""
    if (
        spec.blue_min is None
        or spec.red_max is None
        or spec.green_max is None
        or spec.min_saturation is None
    ):
        raise ConfigurationError("máscara exclude_background_blue incompleta")

    b, g, r = cv2.split(frame_bgr)
    background = (b >= spec.blue_min) & (r <= spec.red_max) & (g <= spec.green_max)
    hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)
    not_chrome = hsv[:, :, 1] >= spec.min_saturation
    gas = (~background) & not_chrome
    return gas.astype(np.uint8) * 255