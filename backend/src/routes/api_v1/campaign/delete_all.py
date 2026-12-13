from backend.src.routes.depends.repo.agent_event_repo_depend import (
    agent_event_repo_depend,
)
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

from src.routes.depends.repo.campaign_repo_depend import (
    campaign_file_repo_depend,
    campaign_repo_depend,
)
from src.routes.depends.repo.vector_repo_depend import (
    vector_repo_depend,
)
from src.routes.http_response.responses import (
    ResponseMessage,
)
from src.usecases.campaign.delete_all import DeleteCampaigns

from ._router import router


@router.delete(
    "/all",
    status_code=200,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def delete_all(
    campaign_repo: ICampaignRepo = Depends(campaign_repo_depend),
    event_repo: IEventRepo = Depends(agent_event_repo_depend),
    file_repo: IFileRepo = Depends(campaign_file_repo_depend),
    vector_repo: IVectorRepo = Depends(vector_repo_depend),
):
    try:
        delete_all_campaigns_usecase = DeleteCampaigns(campaign_repo, event_repo, file_repo, vector_repo)
        return await delete_all_campaigns_usecase.execute()
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))
