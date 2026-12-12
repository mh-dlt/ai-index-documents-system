from typing import Annotated

from fastapi import Depends
from pymongo.asynchronous.mongo_client import (
    AsyncMongoClient,
)
from shared.repo.interface.campaign.i_campaign_repo import (
    ICampaignRepo,
)
from shared.repo.interface.campaign.Ifile_repo import (
    IFileRepo,
)
from shared.repo.mongodb.campaign.campaign_repo import (
    CampaignRepo,
)
from shared.repo.mongodb.campaign.file_repo import (
    FileMongodbRepo,
)

from src.routes.depends.mongo_db_depend import (
    mongo_db_client_depend,
)


def campaign_repo_depend(
    db_client: Annotated[AsyncMongoClient, Depends(mongo_db_client_depend)],
) -> ICampaignRepo:
    return CampaignRepo()


def campaign_file_repo_depend(
    db_client: Annotated[AsyncMongoClient, Depends(mongo_db_client_depend)],
) -> IFileRepo:
    return FileMongodbRepo()