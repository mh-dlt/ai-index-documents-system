from shared.dto.schemas.campaign.file import (
    FileModel,
)
from shared.infra.exceptions.exceptions import (
    AppBaseException,
    OperationFailureException,
)
from shared.repo.interface.campaign.i_campaign_repo import (
    ICampaignRepo,
)
from shared.repo.interface.campaign.Ifile_repo import (
    IFileRepo,
)
from shared.repo.interface.storage.i_storage_repo import (
    IStorageRepo,
)
from shared.schemas.filter.file_filter_criteria import (
    FileFilterCriteria,
)


class GetAllFiles:

    def __init__(
        self,
        file_repo: IFileRepo,
        campaign_repo: ICampaignRepo,
        storage_repo: IStorageRepo,
    ):

        self.file_repo = file_repo
        self.campaign_repo = campaign_repo
        self.storage_repo = storage_repo

    async def execute(
        self,
        campaign_id: str,
        criteria: FileFilterCriteria,
    ) -> list[FileModel]:

        try:
            return await self.file_repo.get_by_campaign_id(campaign_id, criteria)
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")