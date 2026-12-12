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

from src.repo.interface.i_storage_repo import IStorageRepo


class GetFile:

    def __init__(
        self,
        campaign_repo: ICampaignRepo,
        file_repo: IFileRepo,
        storage_repo: IStorageRepo,
    ):

        self.campaign_repo = campaign_repo
        self.file_repo = file_repo
        self.storage_repo = storage_repo

    async def execute(
        self,
        file_id: str,
    ) -> FileModel:

        try:
            return await self.file_repo.get_by_id(file_id)
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")