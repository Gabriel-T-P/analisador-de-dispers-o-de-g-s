from __future__ import annotations

import glob
from pathlib import Path
from typing import Any

import yaml

from gas_dispersion.errors import ConfigurationError
from gas_dispersion.types import AppConfig, GridSpec, MaskSpec, RoiSpec, TemporalSpec

_BACKEND_ROOT = Path(__file__).resolve().parents[2]
_REPO_ROOT = _BACKEND_ROOT.parent
DEFAULT_CONFIG_PATH = _BACKEND_ROOT / "configs" / "default.yaml"

_K_MIN = 8
_K_MAX = 42
_ALLOWED_COLORSPACES = frozenset({"hsv", "rgb"})
_ALLOWED_MASK_METHODS = frozenset({"hsv_range", "exclude_background_blue"})
_ALLOWED_TEMPORAL_MODES = frozenset({"union"})


def backend_root() -> Path:
    return _BACKEND_ROOT


def repo_root() -> Path:
    return _REPO_ROOT


def resolve_media_path(spec: str) -> Path:
    """Paths de mídia no YAML são relativos a backend/ (ex.: ../data/…)."""
    path = Path(spec)
    if path.is_absolute():
        return path
    return (_BACKEND_ROOT / path).resolve()


def resolve_output_dir(spec: str) -> Path:
    path = Path(spec)
    if path.is_absolute():
        return path
    return (_BACKEND_ROOT / path).resolve()


def _require_mapping(data: Any, key: str) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ConfigurationError(f"raiz do YAML deve ser um mapeamento, obteve {type(data).__name__}")
    if key not in data:
        raise ConfigurationError(f"campo obrigatório ausente: {key}")
    block = data[key]
    if not isinstance(block, dict):
        raise ConfigurationError(f"{key} deve ser um mapeamento")
    return block


def _require_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ConfigurationError(f"{name} deve ser inteiro, obteve {value!r}")
    return value


def _parse_roi(block: dict[str, Any]) -> RoiSpec:
    for key in ("x", "y", "width", "height"):
        if key not in block:
            raise ConfigurationError(f"roi.{key} é obrigatório")
    roi = RoiSpec(
        x=_require_int(block["x"], "roi.x"),
        y=_require_int(block["y"], "roi.y"),
        width=_require_int(block["width"], "roi.width"),
        height=_require_int(block["height"], "roi.height"),
    )
    if roi.width <= 0 or roi.height <= 0:
        raise ConfigurationError("roi.width e roi.height devem ser positivos")
    if roi.x < 0 or roi.y < 0:
        raise ConfigurationError("roi.x e roi.y não podem ser negativos")
    return roi


def _parse_color_triplet(value: Any, name: str) -> tuple[int, int, int]:
    if not isinstance(value, (list, tuple)) or len(value) != 3:
        raise ConfigurationError(f"{name} deve ser lista de 3 inteiros")
    return (
        _require_int(value[0], f"{name}[0]"),
        _require_int(value[1], f"{name}[1]"),
        _require_int(value[2], f"{name}[2]"),
    )


def _parse_mask(block: dict[str, Any]) -> MaskSpec:
    method = str(block.get("method", "hsv_range")).lower()
    if method not in _ALLOWED_MASK_METHODS:
        raise ConfigurationError(
            f"mask.method deve ser um de {sorted(_ALLOWED_MASK_METHODS)}, obteve {method!r}"
        )

    if method == "hsv_range":
        if "colorspace" not in block:
            raise ConfigurationError("mask.colorspace é obrigatório para hsv_range")
        colorspace = str(block["colorspace"]).lower()
        if colorspace not in _ALLOWED_COLORSPACES:
            raise ConfigurationError(
                f"mask.colorspace deve ser um de {sorted(_ALLOWED_COLORSPACES)}, obteve {colorspace!r}"
            )
        if "lower" not in block or "upper" not in block:
            raise ConfigurationError("mask.lower e mask.upper são obrigatórios para hsv_range")
        return MaskSpec(
            method=method,
            colorspace=colorspace,
            lower=_parse_color_triplet(block["lower"], "mask.lower"),
            upper=_parse_color_triplet(block["upper"], "mask.upper"),
        )

    for key in ("blue_min", "red_max", "green_max", "min_saturation"):
        if key not in block:
            raise ConfigurationError(f"mask.{key} é obrigatório para exclude_background_blue")
    return MaskSpec(
        method=method,
        blue_min=_require_int(block["blue_min"], "mask.blue_min"),
        red_max=_require_int(block["red_max"], "mask.red_max"),
        green_max=_require_int(block["green_max"], "mask.green_max"),
        min_saturation=_require_int(block["min_saturation"], "mask.min_saturation"),
    )


def _parse_grid(block: dict[str, Any]) -> GridSpec:
    if "k" not in block:
        raise ConfigurationError("grid.k é obrigatório")
    k = _require_int(block["k"], "grid.k")
    if k < _K_MIN or k > _K_MAX:
        raise ConfigurationError(f"grid.k deve estar em [{_K_MIN}, {_K_MAX}], obteve {k}")
    return GridSpec(k=k)


def _parse_temporal(block: dict[str, Any]) -> TemporalSpec:
    if "mode" not in block:
        raise ConfigurationError("temporal.mode é obrigatório")
    mode = str(block["mode"]).lower()
    if mode not in _ALLOWED_TEMPORAL_MODES:
        raise ConfigurationError(
            f"temporal.mode deve ser um de {sorted(_ALLOWED_TEMPORAL_MODES)}, obteve {mode!r}"
        )
    return TemporalSpec(mode=mode)


def _parse_input(data: dict[str, Any]) -> tuple[Path | None, str | None]:
    video_raw = data.get("video_path")
    frames_raw = data.get("frames_glob")

    video_path: Path | None
    if video_raw is None or video_raw == "" or video_raw is False:
        video_path = None
    else:
        video_path = resolve_media_path(str(video_raw))
        if not video_path.is_file():
            raise ConfigurationError(f"video_path não encontrado: {video_path}")

    frames_glob: str | None
    if frames_raw is None or frames_raw == "" or frames_raw is False:
        frames_glob = None
    else:
        frames_glob = str(frames_raw)

    if video_path is None and frames_glob is None:
        raise ConfigurationError("defina video_path ou frames_glob")
    if video_path is not None and frames_glob is not None:
        raise ConfigurationError("use apenas um de video_path ou frames_glob")

    if frames_glob is not None:
        pattern = str(resolve_media_path(frames_glob))
        if not glob.glob(pattern):
            raise ConfigurationError(f"frames_glob não encontrou arquivos: {pattern}")

    return video_path, frames_glob


def load_config(path: Path | None = None) -> AppConfig:
    config_path = path or DEFAULT_CONFIG_PATH
    if not config_path.is_file():
        raise ConfigurationError(f"arquivo de config não encontrado: {config_path}")

    with config_path.open(encoding="utf-8") as fh:
        raw = yaml.safe_load(fh)

    if raw is None:
        raise ConfigurationError("arquivo de config vazio")

    if "fps" not in raw:
        raise ConfigurationError("fps é obrigatório")
    fps = _require_int(raw["fps"], "fps")
    if fps <= 0:
        raise ConfigurationError("fps deve ser positivo")

    video_path, frames_glob = _parse_input(raw)
    roi = _parse_roi(_require_mapping(raw, "roi"))
    mask = _parse_mask(_require_mapping(raw, "mask"))
    grid = _parse_grid(_require_mapping(raw, "grid"))
    temporal = _parse_temporal(_require_mapping(raw, "temporal"))
    output_block = _require_mapping(raw, "output")
    if "directory" not in output_block:
        raise ConfigurationError("output.directory é obrigatório")
    output_dir = resolve_output_dir(str(output_block["directory"]))

    return AppConfig(
        fps=fps,
        roi=roi,
        mask=mask,
        grid=grid,
        temporal=temporal,
        output_dir=output_dir,
        video_path=video_path,
        frames_glob=frames_glob,
    )