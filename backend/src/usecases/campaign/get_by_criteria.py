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


class GetCampaigns:

    def __init__(
        self,
        campaign_repo: ICampaignRepo,
    ):
        self.campaign_repo = campaign_repo

    async def execute(
        self,
    ) -> list[CampaignModel]:

        try:
            return await self.campaign_repo.get_all()
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")
