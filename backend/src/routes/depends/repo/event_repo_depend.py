from typing import Annotated

from fastapi import Depends
from pymongo.asynchronous.mongo_client import (
    AsyncMongoClient,
)
from shared.repo.interface.campaign.i_event_repo import (
    IEventRepo,
)
from shared.repo.mongodb.campaign.event_repo import (
    EventRepo,
)

from src.routes.depends.mongo_db_depend import (
    mongo_db_client_depend,
)


def event_repo_depend(
    db_client: Annotated[AsyncMongoClient, Depends(mongo_db_client_depend)],
) -> IEventRepo:
    return EventRepo()
