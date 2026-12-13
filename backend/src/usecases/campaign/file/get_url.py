from shared.dto.schemas.campaign.campaign import (
    CampaignModel,
)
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


class GetFileUrl:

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
        file_id: str,
    ) -> str:

        try:
            file: FileModel = await self.file_repo.get_by_id(file_id)
            campaign: CampaignModel = await self.campaign_repo.get_by_id(str(file.campaign_id))

            return await self.storage_repo.get_presigned_object(
                f"{campaign.id}/{file.name}",
            )
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")
