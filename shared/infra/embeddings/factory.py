"""Embedding provider selection."""

from functools import lru_cache

from shared.infra.embeddings.provider import (
    DEFAULT_MODEL,
    EmbeddingProvider,
)


@lru_cache(maxsize=1)
def create_embedding_provider() -> EmbeddingProvider:
    return EmbeddingProvider(DEFAULT_MODEL)
