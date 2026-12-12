from fastapi import Depends, HTTPException
from shared.infra.exceptions.exceptions import (
    AppBaseException,
)
from shared.repo.interface.campaign.i_campaign_repo import (
    ICampaignRepo,
)

from src.routes.depends.repo.campaign_repo_depend import (
    campaign_repo_depend,
)
from src.routes.http_response.responses import (
    ResponseMessage,
)
from src.usecases.campaign.get_by_criteria import (
    GetCampaigns,
)

from ._router import router


@router.get(
    "/all",
    status_code=200,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def get_by_criteria(
    campaign_repo: ICampaignRepo = Depends(campaign_repo_depend),
):
    try:
        get_all_campaigns_usecase = GetCampaigns(campaign_repo)
        outputs_list = await get_all_campaigns_usecase.execute()
        return [ output.model_dump(mode="json") for output in outputs_list ]
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))
