from typing import Annotated

from pymongo.asynchronous.mongo_client import AsyncMongoClient

from shared.repo.interface.campaign.i_campaign_repo import ICampaignRepo
from shared.repo.interface.campaign.i_vector_repo import IVectorRepo
from shared.repo.interface.campaign.i_event_repo import IEventRepo
from shared.repo.interface.campaign.Ifile_repo import IFileRepo
from shared.repo.mongodb.campaign.campaign_repo import CampaignRepo
from shared.repo.mongodb.campaign.event_repo import EventRepo
from shared.repo.mongodb.campaign.file_repo import FileMongodbRepo
from shared.repo.qdrant.vector_repo import VectorRepo
from src.infra.context.app_context import AppContext

from .db_depend import db_client_depend
from .depend import Depends


def campaign_repo_depend(
    db_client: Annotated[AsyncMongoClient, Depends(db_client_depend)],
) -> ICampaignRepo:

    return CampaignRepo()


def vector_repo_depend() -> IVectorRepo:

    return VectorRepo(
        AppContext.vector_client.client,
        AppContext.vector_client.params.collection,
        AppContext.vector_client.params.min_score,
    )


def event_repo_depend() -> IEventRepo:

    return EventRepo()


def campaign_file_repo_depend() -> IFileRepo:

    return FileMongodbRepo()