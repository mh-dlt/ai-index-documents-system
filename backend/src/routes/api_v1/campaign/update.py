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
from shared.repo.interface.campaign.i_event_repo import (
    IEventRepo,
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
from src.routes.depends.repo.event_repo_depend import (
    event_repo_depend,
)
from src.routes.http_response.responses import (
    ResponseMessage,
)
from src.schemas.campaign.campaign_input import (
    UpdateCampaignInput,
)
from src.usecases.campaign.update import UpdateCampaign

from ._router import router


@router.patch(
    "/{campaign_id}",
    status_code=200,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def update(
    campaign_id: str,
    entity: UpdateCampaignInput,
    campaign_repo: ICampaignRepo = Depends(campaign_repo_depend),
    event_repo: IEventRepo = Depends(event_repo_depend),
    agent_service: IAgentService = Depends(agent_service_depend),
):
    entity.id = campaign_id

    try:
        update_campaign_usecase = UpdateCampaign(campaign_repo, event_repo)
        output, changed = await update_campaign_usecase.execute(entity)

        # Only the campaign fields changed, so only the enhancer and the
        # campaign vector run; the documents are left untouched.
        if changed:
            await agent_service.register_ad(str(output.id), CampaignPipeline.INFO)

        return output.model_dump(mode="json")
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))
