import numpy as np
import pytest

from gas_dispersion.errors import InvalidGridError
from gas_dispersion.pipeline.grid import partition_grid


def test_partition_grid_empty_mask():
    mask = np.zeros((32, 32), dtype=np.uint8)
    grid = partition_grid(mask, k=16)
    assert grid.k == 16
    assert grid.affected.shape == (2, 2)
    assert not grid.affected.any()
    assert grid.occupancy.sum() == 0.0


def test_partition_grid_single_cell_hit():
    mask = np.zeros((16, 16), dtype=np.uint8)
    mask[0, 0] = 255
    grid = partition_grid(mask, k=16)
    assert grid.affected.shape == (1, 1)
    assert grid.affected[0, 0]
    assert grid.occupancy[0, 0] == pytest.approx(1 / 256)


def test_partition_grid_occupancy_and_edges():
    mask = np.zeros((10, 26), dtype=np.uint8)
    mask[:, :16] = 255
    grid = partition_grid(mask, k=16)
    assert grid.affected.shape == (1, 2)
    assert grid.affected[0, 0]
    assert not grid.affected[0, 1]
    assert grid.occupancy[0, 0] == 1.0
    assert grid.occupancy[0, 1] == 0.0


def test_partition_grid_partial_last_column():
    mask = np.zeros((8, 20), dtype=np.uint8)
    mask[:, :16] = 255
    mask[:, 16:18] = 255
    grid = partition_grid(mask, k=16)
    assert grid.affected.shape == (1, 2)
    assert grid.occupancy[0, 0] == 1.0
    assert grid.occupancy[0, 1] == pytest.approx(16 / 32)


def test_partition_grid_invalid_k():
    mask = np.zeros((16, 16), dtype=np.uint8)
    with pytest.raises(InvalidGridError, match="K deve estar"):
        partition_grid(mask, k=7)


def test_partition_grid_invalid_shape():
    mask = np.zeros((16, 16, 1), dtype=np.uint8)
    with pytest.raises(InvalidGridError, match="2D"):
        partition_grid(mask, k=8)