from __future__ import annotations

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str


class AnalyzeRequest(BaseModel):
    k: int = Field(default=16, ge=8, le=42, description="Lado da célula K×K em pixels")
    frame_limit: int | None = Field(
        default=None,
        ge=1,
        description="Processa no máximo N frames (debug); omitir = sequência inteira",
    )


class ArtifactUrls(BaseModel):
    union_mask: str
    grid_union: str
    grid_exposure: str
    grid_peak_occupancy: str
    grid_exposure_cells: str
    metrics: str


class AnalyzeResponse(BaseModel):
    job_id: str
    frame_count: int
    grid_k: int
    affected_area_fraction: float
    affected_cell_fraction: float
    artifacts: ArtifactUrls