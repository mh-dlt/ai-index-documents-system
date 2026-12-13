from shared.infra.bootstrap.broker import init_broker_client, terminate_broker_client
from shared.infra.bootstrap.database import (
    init_database_client,
    init_vector_database_client,
    terminate_database_client,
    terminate_vector_database_client,
)
from shared.infra.database.mongodb.collections.event import (
    EventCollection,
)
from shared.infra.database.mongodb.collections.file import (
    FileCollection,
)
from shared.infra.bootstrap.storage import (
    init_storage_client,
    terminate_storage_client,
)
from src.infra.settings.settings import settings

from .app_context import AppContext


class AppContextManager:

    @classmethod
    def init_context(cls):

        AppContext.broker_client = init_broker_client(settings.NATS)

    @classmethod
    async def lazy_init_context(cls):

        print("Starting up...")

        await AppContext.broker_client.broker.connect()

        AppContext.db_client = await init_database_client(
            settings.MONGODB,
            document_models=[EventCollection, FileCollection],
        )
        AppContext.vector_client = init_vector_database_client(settings.QDRANT)

        AppContext.storage_client = await init_storage_client(settings.MINIO)

    @classmethod
    async def terminate_context(cls):

        print("Shutting down...")

        await terminate_database_client(AppContext.db_client)
        terminate_vector_database_client(AppContext.vector_client)
        await terminate_storage_client(AppContext.storage_client)
        await terminate_broker_client(AppContext.broker_client)


AppContextManager.init_context()
