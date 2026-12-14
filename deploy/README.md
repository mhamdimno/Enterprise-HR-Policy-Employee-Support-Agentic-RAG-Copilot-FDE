# Free deployment

The app is a stateful FastAPI service (LangGraph + local embeddings + a vector
index), so it needs a container runtime — **not** a Vercel serverless function.

## Why not Vercel

| Constraint | Vercel Hobby | This app |
|---|---|---|
| Runtime | Serverless functions, no Docker | Needs a long-lived container |
| Bundle size | 250 MB unzipped | `torch` + `sentence-transformers` alone exceed it |
| Duration | 10 s default / 60 s Hobby max | Cold start loads a 90 MB embedding model (~20–40 s) |
| Storage | Ephemeral, read-only bundle | Embedded Qdrant needs a writable path |
| Streaming/processes | No persistent background process | LangGraph + single-process Qdrant lock |

Vercel is great for the static case-study page (already on GitHub Pages) but
cannot host this backend for free.

## Recommended: Hugging Face Spaces (Docker, free)

Free CPU basic Space: 2 vCPU, 16 GB RAM, public URL, Dockerfile support, secrets
management. Embedding model is baked into the image; Qdrant runs embedded.

### Option A — one command (recommended)

```bash
pip install -U "huggingface_hub[cli]"
hf auth login                      # paste a token with "write" scope
python deploy/deploy_hf.py         # creates <you>/anmg-hr-policy-copilot
```

The script creates the Space, uploads the app, sets `GROQ_API_KEY`,
`TAVILY_API_KEY` and a generated `ADMIN_API_KEY` as secrets, and sets
`APP_ENV=production`, `QDRANT_LOCAL_PATH=/data/qdrant`,
`RATE_LIMIT_PER_HOUR=40`.

App URL: `https://<you>-anmg-hr-policy-copilot.hf.space`

### Option B — manual (web UI)

1. https://huggingface.co/new-space → **Docker** → blank template.
2. Upload this repository (or run `python deploy/deploy_hf.py --skip-secrets`).
3. Space **Settings → Variables and secrets**:
   - `GROQ_API_KEY` (secret), `TAVILY_API_KEY` (secret), `ADMIN_API_KEY` (secret)
   - `APP_ENV=production`, `QDRANT_LOCAL_PATH=/data/qdrant`, `RATE_LIMIT_PER_HOUR=40`
4. The Space rebuilds automatically; first build takes ~8–15 min (torch + model).

Notes:
- Free Spaces sleep after ~48 h of inactivity; first request after sleep is slow.
- Disk is ephemeral — the sample KB is re-indexed on boot (a few seconds).
- Keep `RATE_LIMIT_PER_HOUR` low: the public demo shares your Groq/Tavily keys.

## Alternative: Render (free web service)

`deploy/render.yaml` is a ready blueprint (Docker, free plan, health check).

1. Push this repo to GitHub, then https://dashboard.render.com/blueprints → **New Blueprint**.
2. Set `GROQ_API_KEY` and `TAVILY_API_KEY` when prompted (`ADMIN_API_KEY` is generated).
3. Free instances (512 MB RAM) may struggle with torch — upgrade to Starter if the
   service is killed during model load. Free instances also spin down after 15 min.

## Alternative: Google Cloud Run / Koyeb / Fly.io

Any container host works with the root `Dockerfile`:

```bash
docker build -t anmg-hr-copilot .
docker run -p 7860:7860 \
  -e GROQ_API_KEY=... -e TAVILY_API_KEY=... \
  -e APP_ENV=production -e ADMIN_API_KEY=... \
  -e QDRANT_LOCAL_PATH=/data/qdrant \
  anmg-hr-copilot
# http://localhost:7860
```

Required env vars:

| Variable | Required | Purpose |
|---|---|---|
| `GROQ_API_KEY` | yes | LLM routing, grading, answers |
| `TAVILY_API_KEY` | recommended | web fallback when the private KB is weak |
| `ADMIN_API_KEY` | yes in production | protects `/api/ingest` |
| `APP_ENV` | yes | `production` disables default admin key |
| `QDRANT_LOCAL_PATH` | yes (self-contained) | embedded Qdrant storage path |
| `QDRANT_URL` | no | set to use Qdrant Cloud instead of embedded |
| `RATE_LIMIT_PER_HOUR` | no | per-IP cap (default 40, `0` disables) |
