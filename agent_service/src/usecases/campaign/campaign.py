from shared.dto.schemas.campaign.campaign import CampaignModel
from shared.repo.interface.campaign.i_campaign_repo import (
    ICampaignRepo,
)
from shared.repo.interface.campaign.i_vector_repo import (
    IVectorRepo,
)
from shared.usecases.campaign.vector import VectorService


class CampaignService:

    def __init__(
        self,
        campaign_repo: ICampaignRepo,
        vector_repo: IVectorRepo | None = None,
    ):

        self.campaign_repo = campaign_repo
        self.vectors = VectorService(vector_repo)

    async def get_by_id(
        self,
        campaign_id: str,
    ) -> CampaignModel:

        return await self.campaign_repo.get_by_id(campaign_id)

    async def update(
        self,
        campaign: CampaignModel,
    ) -> CampaignModel:

        return await self.campaign_repo.update(campaign)
