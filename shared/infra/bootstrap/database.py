from shared.infra.database.mongodb.connection import (
    init_mongodb_client,
)
from shared.infra.database.qdrant.connection import (
    ensure_collection,
    init_qdrant_client,
)
from shared.infra.schemas.database.mongodb import (
    MongodbClient,
    MongodbParams,
)
from shared.infra.schemas.database.qdrant import (
    Qdrant_Client,
    QdrantParams,
)


async def init_mongodb(
    params: MongodbParams,
    document_models: list | None = None,
) -> MongodbClient:

    mongo_client = await init_mongodb_client(
        host=params.host,
        port=params.port,
        username=params.username,
        password=params.password,
        db_name=params.db_name,
        document_models=document_models,
    )

    return MongodbClient(
        params=params,
        client=mongo_client,
    )


async def init_database_client(
    params: MongodbParams,
    document_models: list | None = None,
) -> MongodbClient:

    return await init_mongodb(params, document_models)


async def terminate_database_client(
    context: MongodbClient | None = None,
):

    if not context:
        return

    await context.client.close()


def init_qdrant(
    params: QdrantParams,
) -> Qdrant_Client:

    client = init_qdrant_client(
        host=params.host,
        port=params.port,
    )
    ensure_collection(
        client,
        params.collection,
        params.vector_size,
    )

    return Qdrant_Client(
        params=params,
        client=client,
    )


def init_vector_database_client(
    params: QdrantParams,
) -> Qdrant_Client:

    return init_qdrant(params)


def terminate_vector_database_client(
    context: Qdrant_Client | None = None,
):

    if not context:
        return

    context.client.close()
