from ._router import router
from fastapi import UploadFile, Query, Depends, HTTPException
from src.routes.http_response.responses import ResponseMessage
from src.schemas.campaign.update_file_input import UpdateFileInput
from shared.repo.interface.campaign.i_campaign_repo import ICampaignRepo
from src.routes.depends.repo.campaign_repo_depend import campaign_repo_depend
from shared.repo.interface.campaign.Ifile_repo import IFileRepo
from src.routes.depends.repo.campaign_repo_depend import campaign_file_repo_depend
from src.repo.interface.i_storage_repo import IStorageRepo
from src.routes.depends.storage_depend import storage_repo_depend
from src.gateway.internal.interface.i_agent_service import IAgentService
from src.routes.depends.agent_service_depend import agent_service_depend
from src.infra.settings.settings import settings
from src.usecases.campaign.file.update import UpdateFile
from shared.dto.enums import CampaignPipeline
from shared.infra.exceptions.exceptions import AppBaseException

@router.put(
    "/",
    status_code=200,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def update(
    file: UploadFile | None = None,
    entity: UpdateFileInput = Query(...),
    campaign_repo: ICampaignRepo = Depends(campaign_repo_depend),
    file_repo: IFileRepo = Depends(campaign_file_repo_depend),
    storage_repo: IStorageRepo = Depends(storage_repo_depend),
    agent_service: IAgentService = Depends(agent_service_depend),
):
    try:

        update_file_usecase = UpdateFile(campaign_repo, file_repo, storage_repo)

        if file:
            output = await update_file_usecase.execute(
                entity,
                settings.MINIO.bucket,
                file.file,
                file.filename,
                file.size,
                file.content_type,
            )
        else:
            output = await update_file_usecase.execute(entity, settings.MINIO.bucket)

        if output.id and file:
            await agent_service.register_ad(str(output.campaign_id), CampaignPipeline.DOCUMENTS)

        return output.model_dump(mode="json")

    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))