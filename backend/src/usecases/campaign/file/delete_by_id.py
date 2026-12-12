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


class DeleteFile:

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
        file_id: str,
        bucket_name: str,
    ) -> OperationOutput:

        try:
            file: FileModel = await self.file_repo.get_by_id(file_id)
            campaign: CampaignModel = await self.campaign_repo.get_by_id(str(file.campaign_id))

            result = await self.storage_repo.delete_object(
                bucket_name,
                f"{campaign.id}/{file.name}",
            )

            status = False
            if result:
                status = await self.file_repo.delete_by_id(file.id)

                # A deleted document must not stay searchable.
                if status:
                    await self.vector_repo.delete_by_file(
                        str(campaign.id),
                        str(file.id),
                    )

            return OperationOutput(id=file_id, request="delete/campaign-file", status=status)
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")
