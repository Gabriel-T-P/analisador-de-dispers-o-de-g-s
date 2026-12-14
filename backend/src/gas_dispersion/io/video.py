from __future__ import annotations

import glob
from collections.abc import Iterator
from pathlib import Path

import cv2
import numpy as np

from gas_dispersion.config import resolve_media_path
from gas_dispersion.errors import VideoIOError
from gas_dispersion.types import AppConfig

Frame = np.ndarray


def iter_frames(config: AppConfig) -> Iterator[Frame]:
    if config.video_path is not None:
        yield from _iter_video(config.video_path)
        return
    if config.frames_glob is None:
        raise VideoIOError("nenhuma fonte de frames configurada")
    pattern = str(resolve_media_path(config.frames_glob))
    paths = sorted(glob.glob(pattern))
    if not paths:
        raise VideoIOError(f"nenhum frame em: {pattern}")
    for path in paths:
        frame = cv2.imread(path)
        if frame is None:
            raise VideoIOError(f"falha ao ler frame: {path}")
        yield frame


def _iter_video(path: Path) -> Iterator[Frame]:
    capture = cv2.VideoCapture(str(path))
    if not capture.isOpened():
        raise VideoIOError(f"não foi possível abrir vídeo: {path}")
    try:
        while True:
            ok, frame = capture.read()
            if not ok:
                break
            yield frame
    finally:
        capture.release()