# Backend — dispersão de gás (visão computacional)

Pipeline OpenCV em `src/gas_dispersion/`. Arquitetura: `docs/arquitetura-software.md`.

## Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"          # pipeline + pytest
pip install -e ".[api,dev]"      # incluir FastAPI para a API HTTP
```

## Config

Padrão: `configs/default.yaml`. Paths de mídia a partir de `backend/` (ex.: `../data/…`); saída em `out/` relativo a `backend/`.

```bash
python apps/cli.py --config configs/default.yaml validate
```

## Pipeline (CLI)

```bash
python apps/cli.py validate
python apps/cli.py run
python apps/cli.py run --limit 10
```

## API (FastAPI)

**Produção (Render):** [https://backend-for-tcc.onrender.com](https://backend-for-tcc.onrender.com)

No serviço Render, variável de ambiente **`CORS_ORIGINS`**: URL do front (sem barra final), ex. `https://seu-app.pages.dev`. Várias origens: separar por vírgula. Localhost já é permitido no código.

Requer `pip install -e ".[api,dev]"`. A partir de `backend/`:

```bash
PYTHONPATH=. uvicorn apps.api.main:app --reload --host 0.0.0.0 --port 8000
```

- `GET /health` — status
- `POST /api/analyze` — body JSON: `{"k": 16, "frame_limit": null}` (usa `configs/default.yaml` e frames em `data/`)
- Artefatos em `/api/jobs/<job_id>/union_mask.png`, etc.

Exemplo:

```bash
curl -s http://127.0.0.1:8000/health
curl -s -X POST http://127.0.0.1:8000/api/analyze \
  -H 'Content-Type: application/json' \
  -d '{"k": 16, "frame_limit": 5}'
```

## Testes

```bash
pytest
```

## Calibração ROI / máscara

Guia: `docs/calibracao-roi-mascara.md`

```bash
python scripts/calibrate.py preview --indices 0,50,80,111
python scripts/calibrate.py roi --index 50 --write    # requer display
python scripts/calibrate.py mask --index 80 --write
```

## Scripts (mídia)

- `scripts/build_video.sh` — montar `.mp4` a 30 fps (ffmpeg)
- `scripts/probe_frame.py` — contagem rápida de pixels na máscara

## Interface web

React em `../frontend/`. Ver `frontend/README.md` — subir a API (porta 8000) e `npm run dev` (porta 5173).

## Layout

```text
src/gas_dispersion/   domínio (io, pipeline, run, config)
apps/                 CLI e API (adaptadores finos)
configs/              YAML versionado
tests/                pytest espelhando módulos
```