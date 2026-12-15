"""FastAPI — adaptador fino sobre ``run_analysis``."""

from __future__ import annotations

import os
from dataclasses import replace
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from apps.api.schemas import AnalyzeRequest, AnalyzeResponse, ArtifactUrls, HealthResponse
from gas_dispersion.config import DEFAULT_CONFIG_PATH, backend_root, load_config
from gas_dispersion.errors import (
    ConfigurationError,
    InvalidRoiError,
    InvalidTemporalError,
    VideoIOError,
)
from gas_dispersion.run import run_analysis
from gas_dispersion.types import GridSpec

_JOBS_ROOT = backend_root() / "out" / "jobs"
_PIPELINE_ERRORS = (InvalidRoiError, InvalidTemporalError, VideoIOError, OSError)

_DEFAULT_CORS_ORIGINS = (
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    # Front em produção (Vercel); previews extras via CORS_ORIGINS no Render
    "https://analisador-de-dispers-o-de-g-s.vercel.app",
    "https://gas-dispersion-ui.vercel.app",
)


def _cors_origins() -> list[str]:
    """Origens extras via env ``CORS_ORIGINS`` (vírgula), ex. URL do front em produção."""
    extra = os.environ.get("CORS_ORIGINS", "").strip()
    origins = list(_DEFAULT_CORS_ORIGINS)
    if extra:
        for item in extra.split(","):
            origin = item.strip().rstrip("/")
            if origin and origin not in origins:
                origins.append(origin)
    return origins


def create_app() -> FastAPI:
    _JOBS_ROOT.mkdir(parents=True, exist_ok=True)

    app = FastAPI(
        title="Dispersão de gás — API",
        version="0.1.0",
        description="Executa o pipeline de análise (material configurado em default.yaml).",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=_cors_origins(),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health", response_model=HealthResponse)
    def health() -> HealthResponse:
        return HealthResponse(status="ok")

    @app.post("/api/analyze", response_model=AnalyzeResponse)
    def analyze(body: AnalyzeRequest) -> AnalyzeResponse:
        job_id = uuid4().hex
        out_dir = _JOBS_ROOT / job_id
        base_cfg = load_config(DEFAULT_CONFIG_PATH)
        config = replace(base_cfg, grid=GridSpec(k=body.k), output_dir=out_dir)

        try:
            result = run_analysis(config, frame_limit=body.frame_limit)
        except ConfigurationError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except _PIPELINE_ERRORS as exc:
            raise HTTPException(status_code=500, detail=str(exc)) from exc

        prefix = f"/api/jobs/{job_id}"
        return AnalyzeResponse(
            job_id=job_id,
            frame_count=result.frame_count,
            grid_k=body.k,
            affected_area_fraction=result.affected_area_fraction,
            affected_cell_fraction=result.affected_cell_fraction,
            artifacts=ArtifactUrls(
                union_mask=f"{prefix}/union_mask.png",
                grid_union=f"{prefix}/grid_union.png",
                grid_exposure=f"{prefix}/grid_exposure.png",
                grid_peak_occupancy=f"{prefix}/grid_peak_occupancy.png",
                grid_exposure_cells=f"{prefix}/grid_exposure_cells.json",
                metrics=f"{prefix}/metrics.json",
            ),
        )

    app.mount("/api/jobs", StaticFiles(directory=_JOBS_ROOT), name="jobs")
    return app


app = create_app()