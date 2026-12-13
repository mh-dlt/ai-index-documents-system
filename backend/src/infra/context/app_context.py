from typing import ClassVar

from aiohttp import ClientSession
from shared.dto.enums import Environment
from shared.infra.schemas.broker.nats import NatsClient
from shared.infra.schemas.database.mongodb import (
    MongodbClient,
)
from shared.infra.schemas.database.qdrant import (
    Qdrant_Client,
)

from shared.infra.schemas.storage.minio_client import (
    MinioClient,
)


class AppContext(type):
    environment: ClassVar[Environment | None] = None
    broker_client: ClassVar[NatsClient | None] = None
    mongo_client: ClassVar[MongodbClient | None] = None
    vector_client: ClassVar[Qdrant_Client | None] = None
    storage_client: ClassVar[MinioClient | None] = None
    http_client: ClassVar[ClientSession | None] = None
