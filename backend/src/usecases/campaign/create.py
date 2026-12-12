from shared.dto.schemas.campaign.campaign import (
    CampaignModel,
)
from shared.infra.exceptions.exceptions import (
    AppBaseException,
    OperationFailureException,
)
from shared.repo.interface.campaign.i_campaign_repo import (
    ICampaignRepo,
)

from src.schemas.campaign.campaign_input import (
    CreateCampaignInput,
)


class CreateCampaign:

    def __init__(
        self,
        campaign_repo: ICampaignRepo,
    ):
        self.campaign_repo = campaign_repo

    async def execute(
        self,
        entity: CreateCampaignInput,
    ) -> CampaignModel:

        try:

            campaign_model: CampaignModel = CampaignModel.model_validate(entity, from_attributes=True)
            campaign: CampaignModel = await self.campaign_repo.create(campaign_model)

            return campaign
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")