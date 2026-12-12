from shared.infra.database.mongodb.collections.event import (
    EventCollection,
)
from shared.infra.database.mongodb.collections.file import (
    FileCollection,
)
from shared.infra.database.mongodb.connection import (
    init_mongodb_client,
)
from shared.infra.schemas.database.mongodb import (
    MongodbClient,
    MongodbParams,
)

from src.infra.database.mongodb.collections.chat.conversation import (
    ConversationCollection,
)
from src.infra.database.mongodb.collections.chat.message import (
    MessageCollection,
)


async def init_backend_database(
    params: MongodbParams,
) -> MongodbClient:

    mongo_client = await init_mongodb_client(
        host=params.host,
        port=params.port,
        username=params.username,
        password=params.password,
        db_name=params.db_name,
        document_models=[
            EventCollection,
            FileCollection,
            ConversationCollection,
            MessageCollection,
        ],
    )

    return MongodbClient(
        params=params,
        client=mongo_client,
    )


async def init_database_client(
    params: MongodbParams,
) -> MongodbClient:

    return await init_backend_database(params)
