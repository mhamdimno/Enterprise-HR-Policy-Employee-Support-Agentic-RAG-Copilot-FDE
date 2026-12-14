"""Startup bootstrap: make sure the vector collection exists and is seeded.

On a fresh container (ephemeral disk, embedded Qdrant, or an empty remote
collection) there are no vectors, so every answer would fall back to "weak
evidence". This module indexes the bundled synthetic sample KB on first boot.
"""

import logging
from pathlib import Path

from app.core.config import get_settings
from app.rag.vectorstore import add_documents, ensure_collection, get_client
from app.services.ingestion import SUPPORTED, chunk_documents, load_file

logger = logging.getLogger(__name__)


def vector_count() -> int:
    settings = get_settings()
    client = get_client()
    if not client.collection_exists(settings.qdrant_collection):
        return 0
    return client.count(settings.qdrant_collection, exact=True).count


def bootstrap_index() -> dict:
    """Ensure the collection exists; seed it from data/sample_kb when empty."""
    settings = get_settings()
    ensure_collection()
    count = vector_count()

    if count == 0 and settings.auto_seed:
        folder = Path(settings.sample_kb_dir)
        if not folder.is_dir():
            logger.warning("Sample KB folder not found: %s", folder)
            return {"seeded": 0, "chunks": 0, "vectors": 0}

        docs = []
        for path in sorted(folder.iterdir()):
            if path.is_file() and path.suffix.lower() in SUPPORTED:
                docs.extend(load_file(path))

        if docs:
            chunks = chunk_documents(docs)
            add_documents(chunks)
            count = vector_count()
            logger.info(
                "Seeded sample KB: %s files -> %s chunks -> %s vectors",
                len(docs), len(chunks), count,
            )
            return {"seeded": len(docs), "chunks": len(chunks), "vectors": count}

    logger.info("Vector collection ready with %s vectors", count)
    return {"seeded": 0, "chunks": 0, "vectors": count}
