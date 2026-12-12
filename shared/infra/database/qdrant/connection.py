from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams


def init_qdrant_client(
    host: str,
    port: int,
) -> QdrantClient:

    return QdrantClient(
        host=host,
        port=port,
        check_compatibility=False,
    )


def ensure_collection(
    client: QdrantClient,
    collection_name: str,
    vector_size: int,
) -> None:

    collections = client.get_collections().collections
    collection_exists = any(
        c.name == collection_name for c in collections
    )

    if not collection_exists:
        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(
                size=vector_size,
                distance=Distance.COSINE,
            ),
        )
