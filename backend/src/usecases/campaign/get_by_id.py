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


class GetCampaign:

    def __init__(
        self,
        campaign_repo: ICampaignRepo,
    ):
        self.campaign_repo = campaign_repo

    async def execute(
        self,
        campaign_id: str,
    ) -> CampaignModel:

        try:
            return await self.campaign_repo.get_by_id(campaign_id)
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")
