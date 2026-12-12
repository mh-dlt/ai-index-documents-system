"""Local multilingual embeddings."""

from functools import lru_cache

DEFAULT_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


@lru_cache(maxsize=4)
def _load_model(model_name: str):
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(model_name)


class EmbeddingProvider:

    semantic = True
    dimensions = 384

    def __init__(self, model_name: str = DEFAULT_MODEL):
        self.model_name = model_name or DEFAULT_MODEL

    def embed_documents(
        self, texts: list[str]
    ) -> list[list[float]]:

        if not texts:
            return []
        model = _load_model(self.model_name)
        vectors = model.encode(
            texts,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return [vector.tolist() for vector in vectors]

    def embed_query(self, text: str) -> list[float]:
        return self.embed_documents([text])[0]
