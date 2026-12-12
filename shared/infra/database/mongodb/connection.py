from beanie import init_beanie
from pymongo.asynchronous.database import AsyncDatabase
from pymongo.asynchronous.mongo_client import (
    AsyncMongoClient,
)

from shared.infra.database.mongodb.collections.campaign import CampaignCollection


async def init_mongodb_client(
    host: str,
    port: int,
    username: str,
    password: str,
    db_name: str,
    document_models: list | None = None,
) -> AsyncMongoClient:

    client = AsyncMongoClient(
        host=host,
        port=port,
        username=username,
        password=password,
    )

    database = AsyncDatabase(
        client=client,
        name=db_name,
    )

    models = [CampaignCollection]
    if document_models:
        models.extend(document_models)

    await init_beanie(
        database=database,
        document_models=models,
    )

    return client
