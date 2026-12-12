from pydantic import BaseModel, ConfigDict
from qdrant_client import QdrantClient

from .database_client import VectorDatabaseClient
from .database_params import VectorDatabaseParams


class QdrantParams(VectorDatabaseParams):
    min_score: float = 0.5


class Qdrant_Client(VectorDatabaseClient, BaseModel):
    params: QdrantParams
    client: QdrantClient

    model_config = ConfigDict(
        arbitrary_types_allowed=True,
    )

    def get_dependency(self):
        yield self.client
