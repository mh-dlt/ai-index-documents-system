from fastapi import (
    Depends,
    File,
    HTTPException,
    Query,
    UploadFile,
)
from shared.dto.enums import (
    CampaignPipeline,
)
from shared.infra.exceptions.exceptions import (
    AppBaseException,
)
from shared.repo.interface.campaign.i_campaign_repo import (
    ICampaignRepo,
)
from shared.repo.interface.campaign.Ifile_repo import IFileRepo

from src.gateway.internal.interface.i_agent_service import (
    IAgentService,
)
from src.infra.settings.settings import settings
from src.repo.interface.i_storage_repo import IStorageRepo
from src.routes.depends.agent_service_depend import (
    agent_service_depend,
)
from src.routes.depends.repo.campaign_repo_depend import (
    campaign_file_repo_depend,
    campaign_repo_depend,
)
from src.routes.depends.storage_depend import (
    storage_repo_depend,
)
from src.routes.http_response.responses import (
    ResponseMessage,
)
from src.schemas.campaign.create_file_input import (
    CreateFileInput,
    FileInput,
)
from src.usecases.campaign.file.create import CreateFile

from ._router import router


@router.post(
    "/",
    status_code=201,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def create(
    entity: CreateFileInput = Query(...),
    files: list[UploadFile] = File(None),
    campaign_repo: ICampaignRepo = Depends(campaign_repo_depend),
    file_repo: IFileRepo = Depends(campaign_file_repo_depend),
    storage_repo: IStorageRepo = Depends(storage_repo_depend),
    agent_service: IAgentService = Depends(agent_service_depend),
):
    try:

        files = [
            FileInput(
                file=f.file,
                filename=f.filename,
                size=f.size,
                content_type=f.content_type,
            ) for f in files or []
        ]

        create_file_usecase = CreateFile(campaign_repo, file_repo, storage_repo)

        output = await create_file_usecase.execute(settings.MINIO.bucket, entity, files)

        if output.id:
            await agent_service.register_ad(str(output.campaign_id), CampaignPipeline.DOCUMENTS)

        return output.model_dump(mode="json")

    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))