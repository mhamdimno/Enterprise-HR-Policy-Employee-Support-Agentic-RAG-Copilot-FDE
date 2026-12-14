from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, FieldCondition, Filter, MatchValue, VectorParams

from app.core.config import get_settings

settings = get_settings()


_embeddings = None
_vectorstore = None
_client = None


EMBEDDING_DIMENSIONS = {
    "text-embedding-3-small": 1536,
    "text-embedding-3-large": 3072,
    "text-embedding-ada-002": 1536,
    "all-minilm-l6-v2": 384,
}


def get_embedding_dimension(model_name: str | None = None) -> int:
    name = (model_name or settings.embedding_model or "").strip()
    if not name:
        raise RuntimeError("Embedding model is not configured")
    normalized = name.lower()
    if normalized in EMBEDDING_DIMENSIONS:
        return EMBEDDING_DIMENSIONS[normalized]
    if "text-embedding-3-small" in normalized:
        return 1536
    if "text-embedding-3-large" in normalized:
        return 3072
    if "text-embedding-ada-002" in normalized:
        return 1536
    if "all-minilm" in normalized:
        return 384
    raise ValueError(
        f"Unsupported embedding model '{model_name or settings.embedding_model}' for Qdrant. "
        "Add the matching dimension to EMBEDDING_DIMENSIONS."
    )


def get_embeddings():
    global _embeddings
    if _embeddings is None:
        model_name = (settings.embedding_model or "").strip()
        if not model_name:
            raise RuntimeError("EMBEDDING_MODEL is not configured")

        backend = (settings.embedding_backend or "hf").strip().lower()

        if model_name.lower().startswith(("text-embedding-", "text-embedding-ada")):
            if not settings.openai_api_key:
                raise RuntimeError(
                    "EMBEDDING_MODEL is an OpenAI model but OPENAI_API_KEY is missing. "
                    "Set OPENAI_API_KEY or switch EMBEDDING_MODEL to a local model "
                    "(e.g. sentence-transformers/all-MiniLM-L6-v2)."
                )
            from langchain_openai import OpenAIEmbeddings

            _embeddings = OpenAIEmbeddings(
                model=model_name,
                api_key=settings.openai_api_key,
            )
        elif backend == "fastembed":
            # Torch-free ONNX backend: same model, same 384 dims, ~10x less RAM.
            from app.rag.embeddings import FastEmbeddings

            _embeddings = FastEmbeddings(
                model_name=model_name,
                cache_dir=settings.fastembed_cache_dir or None,
                threads=settings.embedding_threads,
            )
        else:
            from langchain_huggingface import HuggingFaceEmbeddings

            _embeddings = HuggingFaceEmbeddings(
                model_name=model_name,
                encode_kwargs={"normalize_embeddings": True},
            )
    return _embeddings


def get_client() -> QdrantClient:
    """Return a shared Qdrant client (remote URL, local path, or in-memory)."""
    global _client
    if _client is None:
        if settings.qdrant_url:
            _client = QdrantClient(
                url=settings.qdrant_url,
                api_key=settings.qdrant_api_key or None,
            )
        elif settings.qdrant_local_path:
            _client = QdrantClient(path=settings.qdrant_local_path)
        else:
            _client = QdrantClient(location=":memory:")
    return _client


def _existing_vector_size(client: QdrantClient, name: str) -> int | None:
    vectors = client.get_collection(name).config.params.vectors
    if isinstance(vectors, dict):
        first = next(iter(vectors.values()), None)
        return getattr(first, "size", None)
    return getattr(vectors, "size", None)


def ensure_collection(client: QdrantClient | None = None) -> QdrantClient:
    """Create the collection if missing, recreating it when the dimension changed."""
    client = client or get_client()
    name = settings.qdrant_collection
    dimension = get_embedding_dimension()

    if client.collection_exists(name):
        current = _existing_vector_size(client, name)
        if current is not None and current != dimension:
            client.delete_collection(name)

    if not client.collection_exists(name):
        client.create_collection(
            name,
            vectors_config=VectorParams(size=dimension, distance=Distance.COSINE),
        )

    return client


# Backwards-compatible alias for the old Pinecone-named helper.
def ensure_index() -> QdrantClient:
    return ensure_collection()


def get_vectorstore() -> QdrantVectorStore:
    global _vectorstore
    if _vectorstore is None:
        client = ensure_collection()
        _vectorstore = QdrantVectorStore(
            client=client,
            collection_name=settings.qdrant_collection,
            embedding=get_embeddings(),
        )
    return _vectorstore


def reset_collection() -> None:
    """Drop the collection (and cached store) so ingestion starts clean."""
    global _vectorstore
    client = get_client()
    if client.collection_exists(settings.qdrant_collection):
        client.delete_collection(settings.qdrant_collection)
    _vectorstore = None


def _namespace_filter(namespace: str | None) -> Filter | None:
    value = (namespace if namespace is not None else settings.qdrant_namespace).strip()
    if not value:
        return None
    return Filter(
        must=[FieldCondition(key="metadata.namespace", match=MatchValue(value=value))]
    )


def get_retriever(namespace: str | None = None):
    search_kwargs: dict = {"k": settings.top_k}
    payload_filter = _namespace_filter(namespace)
    if payload_filter is not None:
        search_kwargs["filter"] = payload_filter
    return get_vectorstore().as_retriever(search_kwargs=search_kwargs)


def add_documents(chunks, namespace: str | None = None):
    value = (namespace if namespace is not None else settings.qdrant_namespace).strip()
    if value:
        for chunk in chunks:
            chunk.metadata = {**chunk.metadata, "namespace": value}
    return get_vectorstore().add_documents(chunks)
