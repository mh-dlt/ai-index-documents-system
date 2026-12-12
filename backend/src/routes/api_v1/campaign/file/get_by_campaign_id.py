from ._router import router
from fastapi import Depends, Query, HTTPException
from src.routes.http_response.responses import ResponseMessage
from shared.schemas.filter.file_filter_criteria import FileFilterCriteria
from shared.repo.interface.campaign.i_campaign_repo import ICampaignRepo
from src.routes.depends.repo.campaign_repo_depend import campaign_repo_depend
from shared.repo.interface.campaign.Ifile_repo import IFileRepo
from src.routes.depends.repo.campaign_repo_depend import campaign_file_repo_depend
from src.repo.interface.i_storage_repo import IStorageRepo
from src.routes.depends.storage_depend import storage_repo_depend
from src.usecases.campaign.file.get_by_campaign_id import GetAllFiles
from shared.infra.exceptions.exceptions import AppBaseException

@router.get(
    "/all",
    status_code=200,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def get_by_campaign_id(
    campaign_id: str = Query(...),
    criteria: FileFilterCriteria = Depends(),
    campaign_repo: ICampaignRepo = Depends(campaign_repo_depend),
    file_repo: IFileRepo = Depends(campaign_file_repo_depend),
    storage_repo: IStorageRepo = Depends(storage_repo_depend),
):
    try:
        get_all_files_usecase = GetAllFiles(campaign_repo, file_repo, storage_repo)
        outputs_list = await get_all_files_usecase.execute(campaign_id, criteria)
        return [ output.model_dump(mode="json") for output in outputs_list ]
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))