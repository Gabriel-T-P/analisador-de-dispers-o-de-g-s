from __future__ import annotations

import pytest

fastapi = pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

from apps.api.main import create_app


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app())


def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_analyze_validation_rejects_k(client: TestClient) -> None:
    response = client.post("/api/analyze", json={"k": 4})
    assert response.status_code == 422


def test_analyze_limit_one(client: TestClient) -> None:
    response = client.post("/api/analyze", json={"k": 16, "frame_limit": 1})
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["frame_count"] == 1
    assert body["job_id"]
    assert body["artifacts"]["union_mask"].startswith("/api/jobs/")

    png = client.get(body["artifacts"]["union_mask"])
    assert png.status_code == 200
    assert png.headers["content-type"] == "image/png"

    cells = client.get(body["artifacts"]["grid_cells"])
    assert cells.status_code == 200
    payload = cells.json()
    assert payload["version"] == 1
    assert payload["grid_k"] == 16
    assert len(payload["exposure"]) == payload["rows"]
    assert len(payload["union_cell_fraction"]) == payload["rows"]