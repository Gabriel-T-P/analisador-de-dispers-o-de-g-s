from pathlib import Path

import pytest
import yaml

from gas_dispersion.config import DEFAULT_CONFIG_PATH, load_config
from gas_dispersion.errors import ConfigurationError


def test_load_default_config():
    cfg = load_config(DEFAULT_CONFIG_PATH)
    assert cfg.grid.k == 16
    assert cfg.frames_glob is not None
    assert cfg.fps == 30


def test_k_out_of_range(tmp_path: Path):
    data = yaml.safe_load(DEFAULT_CONFIG_PATH.read_text(encoding="utf-8"))
    data["grid"]["k"] = 4
    path = tmp_path / "bad.yaml"
    path.write_text(yaml.dump(data), encoding="utf-8")
    with pytest.raises(ConfigurationError, match="grid.k"):
        load_config(path)


def test_k_above_max(tmp_path: Path):
    data = yaml.safe_load(DEFAULT_CONFIG_PATH.read_text(encoding="utf-8"))
    data["grid"]["k"] = 50
    path = tmp_path / "bad.yaml"
    path.write_text(yaml.dump(data), encoding="utf-8")
    with pytest.raises(ConfigurationError, match="grid.k"):
        load_config(path)


def test_missing_roi_width(tmp_path: Path):
    data = yaml.safe_load(DEFAULT_CONFIG_PATH.read_text(encoding="utf-8"))
    del data["roi"]["width"]
    path = tmp_path / "bad.yaml"
    path.write_text(yaml.dump(data), encoding="utf-8")
    with pytest.raises(ConfigurationError, match="roi.width"):
        load_config(path)