from fastapi import Depends, HTTPException
from shared.infra.exceptions.exceptions import (
    AppBaseException,
)
from shared.repo.interface.campaign.i_campaign_repo import (
    ICampaignRepo,
)
from shared.repo.interface.campaign.i_event_repo import (
    IEventRepo,
)
from shared.repo.interface.campaign.i_vector_repo import (
    IVectorRepo,
)
from shared.repo.interface.campaign.Ifile_repo import (
    IFileRepo,
)
from shared.repo.interface.storage.i_storage_repo import (
    IStorageRepo,
)

from src.routes.depends.repo.campaign_repo_depend import (
    campaign_file_repo_depend,
    campaign_repo_depend,
)
from src.routes.depends.repo.event_repo_depend import (
    event_repo_depend,
)
from src.routes.depends.repo.vector_repo_depend import (
    vector_repo_depend,
)
from src.routes.depends.storage_depend import (
    storage_repo_depend,
)
from src.routes.http_response.responses import (
    ResponseMessage,
)
from src.usecases.campaign.delete_by_id import (
    DeleteCampaign,
)

from ._router import router


@router.delete(
    "/{campaign_id}",
    status_code=200,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def delete_by_id(
    campaign_id: str,
    campaign_repo: ICampaignRepo = Depends(campaign_repo_depend),
    event_repo: IEventRepo = Depends(event_repo_depend),
    vector_repo: IVectorRepo = Depends(vector_repo_depend),
    file_repo: IFileRepo = Depends(campaign_file_repo_depend),
    storage_repo: IStorageRepo = Depends(storage_repo_depend),
):
    try:
        delete_campaign_usecase = DeleteCampaign(campaign_repo, event_repo, vector_repo, file_repo, storage_repo)
        return await delete_campaign_usecase.execute(campaign_id)
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))
