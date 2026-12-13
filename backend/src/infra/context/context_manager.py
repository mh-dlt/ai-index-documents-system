import logging

from aiohttp import ClientSession
from shared.infra.bootstrap.broker import (
    init_broker_client,
    terminate_broker_client,
)
from shared.infra.bootstrap.database import (
    init_vector_database_client,
    terminate_database_client,
    terminate_vector_database_client,
)

from src.infra.bootstrap.database import (
    init_database_client,
)
from shared.infra.bootstrap.storage import (
    init_storage_client,
    terminate_storage_client,
)
from src.infra.settings.settings import settings

from .app_context import AppContext

logger = logging.getLogger(__name__)


class AppContextManager:
    @classmethod
    def init_context(cls):
        AppContext.environment = None

        AppContext.broker_client = init_broker_client(settings.NATS)

    @classmethod
    async def lazy_init_context(cls):

        print("     Starting up...     ")

        AppContext.environment = settings.ENVIRONMENT

        await AppContext.broker_client.broker.connect()

        if settings.MONGODB is None:
            raise RuntimeError(
                "MONGODB settings are required"
            )
        AppContext.mongo_client = await init_database_client(
            settings.MONGODB
        )
        AppContext.vector_client = init_vector_database_client(
            settings.QDRANT
        )

        AppContext.storage_client = await init_storage_client(
            settings.MINIO
        )

        AppContext.http_client = ClientSession()

    @classmethod
    async def terminate_context(cls):

        print("Shutting down...     ")

        await terminate_database_client(AppContext.mongo_client)
        terminate_vector_database_client(AppContext.vector_client)
        await terminate_storage_client(AppContext.storage_client)
        await terminate_broker_client(AppContext.broker_client)
        if AppContext.http_client:
            await AppContext.http_client.close()
        AppContext.broker_client = None
        AppContext.mongo_client = None
        AppContext.vector_client = None
        AppContext.cache_client = None
        AppContext.storage_client = None
        AppContext.http_client = None


AppContextManager.init_context()
