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
from shared.repo.interface.campaign.i_vector_repo import (
    IVectorRepo,
)
from shared.repo.interface.campaign.Ifile_repo import (
    IFileRepo,
)
from shared.schemas.operation.operation_output import (
    OperationOutput,
)

from src.repo.interface.i_storage_repo import IStorageRepo


class DeleteAllFiles:

    def __init__(
        self,
        campaign_repo: ICampaignRepo,
        file_repo: IFileRepo,
        storage_repo: IStorageRepo,
        vector_repo: IVectorRepo,
    ):

        self.campaign_repo = campaign_repo
        self.file_repo = file_repo
        self.storage_repo = storage_repo
        self.vector_repo = vector_repo

    async def execute(
        self,
        campaign_id: str,
        bucket_name: str,
    ) -> OperationOutput:

        try:
            campaign: CampaignModel = await self.campaign_repo.get_by_id(campaign_id)
            files: list[FileModel] = await self.file_repo.get_by_campaign_id(campaign_id)

            status = True if files else False
            for file in files:
                result = await self.storage_repo.delete_object(
                    bucket_name,
                    f"{campaign.id}/{file.name}",
                )
                if result:
                    await self.file_repo.delete_by_id(file.id)
                    await self.vector_repo.delete_by_file(
                        str(campaign.id),
                        str(file.id),
                    )
                else:
                    status = False

            return OperationOutput(id=campaign_id, request="delete/all-campaign-files", status=status)
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")
