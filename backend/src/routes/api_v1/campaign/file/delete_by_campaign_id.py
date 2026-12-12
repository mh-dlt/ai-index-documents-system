from ._router import router
from fastapi import Depends, Query, HTTPException
from src.routes.http_response.responses import ResponseMessage
from shared.repo.interface.campaign.i_campaign_repo import ICampaignRepo
from src.routes.depends.repo.campaign_repo_depend import campaign_repo_depend
from shared.repo.interface.campaign.Ifile_repo import IFileRepo
from src.routes.depends.repo.campaign_repo_depend import campaign_file_repo_depend
from shared.repo.interface.campaign.i_vector_repo import IVectorRepo
from src.repo.interface.i_storage_repo import IStorageRepo
from src.routes.depends.storage_depend import storage_repo_depend
from src.routes.depends.repo.vector_repo_depend import vector_repo_depend
from src.infra.settings.settings import settings
from src.usecases.campaign.file.delete_by_campaign_id import DeleteAllFiles
from shared.infra.exceptions.exceptions import AppBaseException

@router.delete(
    "/all",
    status_code=201,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def delete_by_campaign_id(
    campaign_id: str = Query(...),
    campaign_repo: ICampaignRepo = Depends(campaign_repo_depend),
    file_repo: IFileRepo = Depends(campaign_file_repo_depend),
    storage_repo: IStorageRepo = Depends(storage_repo_depend),
    vector_repo: IVectorRepo = Depends(vector_repo_depend),
):
    try:
        delete_all_files_usecase = DeleteAllFiles(campaign_repo, file_repo, storage_repo, vector_repo)
        output = await delete_all_files_usecase.execute(campaign_id, settings.MINIO.bucket)
        return output.model_dump(mode="json")
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))