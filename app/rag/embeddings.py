"""Torch-free embedding backend for deployment.

Wraps `fastembed` (ONNX) in LangChain's Embeddings interface. Uses the same
model as local development (`sentence-transformers/all-MiniLM-L6-v2`,
384 dimensions), so the knowledge base is interchangeable — no torch, ~290 MB
peak RSS instead of ~560 MB.
"""

import math

from langchain_core.embeddings import Embeddings


class FastEmbeddings(Embeddings):
    def __init__(self, model_name: str, cache_dir: str | None = None, threads: int | None = None):
        from fastembed import TextEmbedding

        self._model = TextEmbedding(
            model_name=model_name,
            cache_dir=cache_dir or None,
            threads=threads,
        )

    @staticmethod
    def _normalize(vector) -> list[float]:
        values = [float(v) for v in vector]
        norm = math.sqrt(sum(v * v for v in values)) or 1.0
        return [v / norm for v in values]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._normalize(v) for v in self._model.embed(list(texts))]

    def embed_query(self, text: str) -> list[float]:
        return self._normalize(next(self._model.query_embed(text)))
