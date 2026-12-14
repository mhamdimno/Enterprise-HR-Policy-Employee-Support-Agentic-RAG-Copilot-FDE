FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PORT=7860 \
    APP_ENV=production \
    QDRANT_LOCAL_PATH=/data/qdrant \
    EMBEDDING_BACKEND=fastembed \
    EMBEDDING_THREADS=1 \
    FASTEMBED_CACHE_DIR=/app/.cache/fastembed

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements-slim.txt .
RUN pip install -r requirements-slim.txt

# Bake the ONNX embedding model in: same MiniLM model/384 dims, no torch.
RUN python -c "from fastembed import TextEmbedding; \
    TextEmbedding('sentence-transformers/all-MiniLM-L6-v2', cache_dir='/app/.cache/fastembed')"

COPY app ./app
COPY templates ./templates
COPY static ./static
COPY data/sample_kb ./data/sample_kb
COPY ingest_sample_kb.py run.py ./

RUN mkdir -p /data \
    && useradd --create-home --uid 1000 appuser \
    && chown -R appuser:appuser /app /data

USER appuser

EXPOSE 7860

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD curl -fsS "http://127.0.0.1:${PORT}/api/health" || exit 1

# One worker: embedded Qdrant holds a single-process lock.
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-7860} --workers 1"]
