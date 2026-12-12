import tempfile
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
from src.schemas.campaign.update_file_input import (
    UpdateFileInput,
)


class UpdateFile:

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
        entity: UpdateFileInput,
        bucket_name: str,
        file: tempfile.SpooledTemporaryFile | None = None,
        file_name: str | None = None,
        file_size: int | None = None,
        content_type: str | None = None,
    ) -> FileModel:

        try:
            file_model: FileModel = FileModel.model_validate(entity, from_attributes=True)
            existing: FileModel = await self.file_repo.get_by_id(entity.id)
            campaign: CampaignModel = await self.campaign_repo.get_by_id(str(existing.campaign_id))
            prev_name = existing.name

            if all([file, file_name, file_size, content_type]):
                name = Path(file_name).name
                new_object_name = f"{campaign.id}/{name}"
                prev_object_name = f"{campaign.id}/{prev_name}"

                try:
                    result = await self.storage_repo.upload_object(
                        bucket_name,
                        new_object_name,
                        file,
                        file_size,
                        content_type,
                    )
                    if result:
                        file_model.name = name
                        # Replaced content goes back to the agents' queue.
                        file_model.is_proccessed = False
                        file_model: FileModel = await self.file_repo.update(file_model)
                        await self.storage_repo.delete_object(bucket_name, prev_object_name)
                except:
                    await self.file_repo.update(existing)
                    await self.storage_repo.delete_object(bucket_name, new_object_name)
            else:
                file_model: FileModel = await self.file_repo.update(file_model)

            return file_model
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")