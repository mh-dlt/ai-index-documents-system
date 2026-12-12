from typing import Annotated

from fastapi import Depends
from pymongo.asynchronous.mongo_client import (
    AsyncMongoClient,
)
from pymongo.errors import PyMongoError

from .mongo_db_depend import mongo_db_client_depend


async def db_health_check_depend(
    client: Annotated[
        AsyncMongoClient, Depends(mongo_db_client_depend)
    ],
) -> bool:
    try:
        await client.admin.command("ping")
    except PyMongoError:
        return False
    return True
