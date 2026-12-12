from ._router import router
from fastapi import Depends, Query, HTTPException
from src.routes.http_response.responses import ResponseMessage
from shared.repo.interface.campaign.i_campaign_repo import ICampaignRepo
from src.routes.depends.repo.campaign_repo_depend import campaign_repo_depend
from shared.repo.interface.campaign.Ifile_repo import IFileRepo
from src.routes.depends.repo.campaign_repo_depend import campaign_file_repo_depend
from src.repo.interface.i_storage_repo import IStorageRepo
from src.routes.depends.storage_depend import storage_repo_depend
from src.usecases.campaign.file.get_by_id import GetFile
from shared.infra.exceptions.exceptions import AppBaseException

@router.get(
    "/",
    status_code=200,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def get_by_id(
    file_id: str = Query(...),
    campaign_repo: ICampaignRepo = Depends(campaign_repo_depend),
    file_repo: IFileRepo = Depends(campaign_file_repo_depend),
    storage_repo: IStorageRepo = Depends(storage_repo_depend),
):
    try:
        get_file_usecase = GetFile(campaign_repo, file_repo, storage_repo)
        output = await get_file_usecase.execute(file_id)
        return output.model_dump(mode="json")
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))