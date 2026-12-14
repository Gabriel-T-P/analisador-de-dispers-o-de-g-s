# Interface — dispersão de gás

Interface minimalista para demonstrar a análise sobre o material de simulação.

## Pré-requisito

API em execução (`backend/`):

```bash
pip install -e ".[api,dev]"
PYTHONPATH=. uvicorn apps.api.main:app --reload --port 8000
```

## Desenvolvimento

```bash
cd frontend
cp .env.example .env   # opcional; padrão http://127.0.0.1:8000
npm install
npm run dev
```

**API em produção:** `https://backend-for-tcc.onrender.com` — configure `VITE_API_URL` no host do front (ver `.env.production.example`). No Render (backend), defina `CORS_ORIGINS` com a URL do site publicado.

Abra http://localhost:5173

A interface usa **carrossel** nos instantes do vídeo, **clique para ampliar** (lightbox) nos frames e nos mapas de resultado, e mapas em grade com renderização mais nítida ao zoom.

Na abertura, o painel **Servidor** chama `GET /health` (até ~90 s de espera para cold start do Render free). O botão **Acordar servidor** repete essa verificação; **Analisar sequência** só habilita com status &quot;Servidor pronto&quot;.

## Frames de exemplo

Imagens em `public/demo/` (cópias estáticas de instantes da sequência). Para atualizar:

```bash
# a partir da raiz do repositório — ajuste os arquivos de origem se necessário
cp data/HoC_Ideal_0002.png frontend/public/demo/instante-01.png
# … ver comentários em src/config.ts (DEMO_FRAMES)
```

## Build

```bash
npm run build
npm run preview
```