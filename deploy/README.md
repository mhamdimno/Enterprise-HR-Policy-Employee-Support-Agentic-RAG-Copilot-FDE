# Free deployment

The app is a stateful FastAPI service (LangGraph + local embeddings + a vector
index), so it needs a container runtime — **not** a Vercel serverless function.

## Why not Vercel

| Constraint | Vercel Hobby | This app |
|---|---|---|
| Runtime | Serverless functions, no Docker | Needs a long-lived container |
| Bundle size | 250 MB unzipped | `torch` alone exceeds it (the slim image is 1.18 GB) |
| Duration | 10 s default / 60 s Hobby max | Cold start seeds a vector index |
| Storage | Ephemeral, read-only bundle | Embedded Qdrant needs a writable path |
| Processes | No persistent process | Single-process Qdrant lock |

Vercel is fine for a static case-study page (already on GitHub Pages), not this backend.

## About Hugging Face Spaces

Docker Spaces on the free CPU tier now require a **PRO subscription** (only static
Spaces are free). `deploy/deploy_hf.py` is kept for PRO accounts — it creates the
Space, uploads, and sets secrets in one command.

## Recommended: Render (free Docker web service)

`render.yaml` at the repo root is a one-click blueprint: Docker, free plan,
health check on `/api/health`, auto-deploy on push.

1. Open: https://render.com/deploy?repo=https://github.com/mhamdimno/Enterprise-HR-Policy-Employee-Support-Agentic-RAG-Copilot-FDE
2. Sign in with GitHub (no card needed for the free plan).
3. Paste `GROQ_API_KEY` and `TAVILY_API_KEY` when prompted
   (`ADMIN_API_KEY` is generated automatically).
4. Wait for the build (~5–8 min) and open the service URL.

Free-tier behaviour: 512 MB RAM, shared CPU, sleeps after 15 min idle — the first
request afterwards takes ~20–40 s. The measured footprint is ~360 MB, so it fits.

## Vercel as a front door (optional)

Vercel cannot host the backend (250 MB function limit vs ~544 MB runtime), but it can
proxy to Render for free via rewrites — no function bundle involved. See
[`deploy/vercel/`](vercel/README.md):

```bash
cd deploy/vercel && ./set-target.sh https://your-service.onrender.com
npx vercel --prod
```

## Other container hosts

Any Docker host works with the root `Dockerfile`:

```bash
docker build -t anmg-hr-copilot .
docker run -p 7860:7860 \
  -e GROQ_API_KEY=... -e TAVILY_API_KEY=... \
  -e APP_ENV=production -e ADMIN_API_KEY=... \
  -e QDRANT_LOCAL_PATH=/data/qdrant \
  anmg-hr-copilot
# http://localhost:7860
```

Cloud Run (free tier, needs billing enabled), Koyeb (512 MB), Fly.io and
Northflank all accept this image. If the host gives < 512 MB RAM, set
`RATE_LIMIT_PER_HOUR=10` and keep `EMBEDDING_THREADS=1`.

## Environment

| Variable | Required | Purpose |
|---|---|---|
| `GROQ_API_KEY` | yes | LLM routing, grading, answers |
| `TAVILY_API_KEY` | recommended | web fallback when the private KB is weak |
| `ADMIN_API_KEY` | yes in production | protects `/api/ingest` |
| `APP_ENV` | yes | `production` disables the default admin key |
| `QDRANT_LOCAL_PATH` | yes (self-contained) | embedded Qdrant storage path |
| `EMBEDDING_BACKEND` | no | `fastembed` (ONNX, ~290 MB) or `hf` (torch, ~560 MB) |
| `QDRANT_URL` | no | set to use Qdrant Cloud instead of embedded |
| `RATE_LIMIT_PER_HOUR` | no | per-IP cap (default 40, `0` disables) |

## Image notes

- **Slim (default):** CPU-only ONNX embeddings (`fastembed`), same MiniLM model and
  384 dimensions, no torch — 1.18 GB image, **~360 MB RSS**.
- **Full:** local development uses `requirements.txt` (torch) with `EMBEDDING_BACKEND=hf`.
- Both backends produce interchangeable vectors; re-index if you switch
  (`python ingest_sample_kb.py --reset`).
