from shared.infra.exceptions.exceptions import (
    AppBaseException,
    OperationFailureException,
)
from shared.repo.interface.campaign.i_campaign_repo import (
    ICampaignRepo,
)
from shared.repo.interface.campaign.i_event_repo import (
    IEventRepo,
)
from shared.repo.interface.campaign.i_vector_repo import (
    IVectorRepo,
)
from shared.repo.interface.campaign.Ifile_repo import (
    IFileRepo,
)


class DeleteCampaigns:

    def __init__(
        self,
        campaign_repo: ICampaignRepo,
        event_repo: IEventRepo,
        file_repo: IFileRepo,
        vector_repo: IVectorRepo,
    ):
        self.campaign_repo = campaign_repo
        self.event_repo = event_repo
        self.file_repo = file_repo
        self.vector_repo = vector_repo

    async def execute(
        self,
    ) -> bool:

        try:
            await self.campaign_repo.delete_all()
            await self.event_repo.delete_all()
            await self.file_repo.delete_all()
            await self.vector_repo.delete_all()
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")
