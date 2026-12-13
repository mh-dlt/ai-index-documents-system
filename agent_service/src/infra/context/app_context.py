from typing import ClassVar

from shared.infra.schemas.broker.nats import NatsClient
from shared.infra.schemas.database.mongodb import MongodbClient
from shared.infra.schemas.database.qdrant import Qdrant_Client
from shared.infra.schemas.storage.minio_client import MinioClient


class AppContext(type):
    broker_client: ClassVar[NatsClient] = None
    db_client: ClassVar[MongodbClient] = None
    vector_client: ClassVar[Qdrant_Client] = None
    storage_client: ClassVar[MinioClient] = None
