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
from shared.repo.interface.storage.i_storage_repo import (
    IStorageRepo,
)
from shared.schemas.filter.event_filter_criteria import (
    EventFilterCriteria,
)


class DeleteCampaign:

    def __init__(
        self,
        campaign_repo: ICampaignRepo,
        event_repo: IEventRepo,
        vector_repo: IVectorRepo,
        file_repo: IFileRepo,
        storage_repo: IStorageRepo,
    ):
        self.campaign_repo = campaign_repo
        self.event_repo = event_repo
        self.vector_repo = vector_repo
        self.file_repo = file_repo
        self.storage_repo = storage_repo

    async def execute(
        self,
        campaign_id: str,
    ) -> bool:

        try:
            await self.event_repo.delete_by_campaign(EventFilterCriteria(campaign_id=campaign_id))
            await self.vector_repo.delete([campaign_id])
            await self.storage_repo.delete_objects(campaign_id)
            await self.file_repo.delete_by_campaign_id(campaign_id)
            return await self.campaign_repo.delete_by_id(campaign_id)
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")
