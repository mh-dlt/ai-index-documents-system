from shared.dto.schemas.campaign.campaign import CampaignModel
from shared.infra.database.mongodb.collections.campaign import (
    CampaignCollection,
)
from shared.repo.interface.campaign.i_campaign_repo import (
    ICampaignRepo,
)
from shared.repo.mongodb._base import BaseRepository


class CampaignRepo(
    BaseRepository[CampaignModel, CampaignCollection],
    ICampaignRepo,
):

    def __init__(
        self,
    ):
        
        super().__init__(
            model=CampaignModel,
            document=CampaignCollection,
        )