from fastapi import HTTPException

from src.infra.context.app_context import AppContext


def mongo_db_client_depend():
    client = AppContext.mongo_client
    if client is None:
        raise HTTPException(
            status_code=503,
            detail="mongodb is not initialized",
        )
    yield from client.get_dependency()
