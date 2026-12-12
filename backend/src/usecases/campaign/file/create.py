from pathlib import Path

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

from src.repo.interface.i_storage_repo import IStorageRepo
from src.schemas.campaign.create_file_input import (
    CreateFileInput,
    FileInput,
)


class CreateFile:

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
        bucket_name: str,
        entity: CreateFileInput,
        files: list[FileInput],
    ) -> FileModel:

        try:
            file_model: FileModel = FileModel.model_validate(entity, from_attributes=True)
            campaign: CampaignModel = await self.campaign_repo.get_by_id(entity.campaign_id)
            
            for file in files:

                if not file.filename:
                    continue

                name = Path(file.filename).name
                object_name = f"{campaign.id}/{name}"
                file_model = FileModel(
                    campaign_id=campaign.id,
                    name=name,
                    is_proccessed=False,
                )

                try:
                    result = await self.storage_repo.upload_object(
                        bucket_name,
                        object_name,
                        file.file,
                        file.size,
                        file.content_type,
                    )
                    if result:
                        file_model: FileModel = await self.file_repo.create(file_model)
                except:
                    if file_model.id:
                        await self.file_repo.delete_by_id(file_model.id)
                    await self.storage_repo.delete_object(bucket_name, object_name)

            return file_model
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")