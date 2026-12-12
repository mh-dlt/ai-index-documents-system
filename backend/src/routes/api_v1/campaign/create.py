from fastapi import (
    Depends,
    HTTPException,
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

from src.gateway.internal.interface.i_agent_service import (
    IAgentService,
)
from src.routes.depends.agent_service_depend import (
    agent_service_depend,
)
from src.routes.depends.repo.campaign_repo_depend import (
    campaign_repo_depend,
)
from src.routes.http_response.responses import (
    ResponseMessage,
)
from src.schemas.campaign.campaign_input import (
    CreateCampaignInput,
)
from src.usecases.campaign.create import CreateCampaign

from ._router import router


@router.post(
    "/",
    status_code=201,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def create(
    entity: CreateCampaignInput,
    campaign_repo: ICampaignRepo = Depends(campaign_repo_depend),
    agent_service: IAgentService = Depends(agent_service_depend),
):
    try:
        create_campaign_usecase = CreateCampaign(campaign_repo)
        output = await create_campaign_usecase.execute(entity)
        await agent_service.register_ad(str(output.id), CampaignPipeline.FULL)
        return output.model_dump(mode="json")
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))