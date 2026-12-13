from fastapi import Depends, HTTPException, Query
from shared.infra.exceptions.exceptions import (
    AppBaseException,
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
from shared.schemas.filter.file_filter_criteria import (
    FileFilterCriteria,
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
from src.usecases.campaign.file.get_by_campaign_id import (
    GetAllFiles,
)

from ._router import router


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
    file_repo: IFileRepo = Depends(campaign_file_repo_depend),
    campaign_repo: ICampaignRepo = Depends(campaign_repo_depend),
    storage_repo: IStorageRepo = Depends(storage_repo_depend),
):
    try:
        get_all_files_usecase = GetAllFiles(file_repo, campaign_repo, storage_repo)
        outputs_list = await get_all_files_usecase.execute(campaign_id, criteria)
        return [ output.model_dump(mode="json") for output in outputs_list ]
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))