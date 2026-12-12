from fastapi import Depends, HTTPException
from shared.infra.exceptions.exceptions import (
    AppBaseException,
)
from shared.repo.interface.campaign.i_event_repo import (
    IEventRepo,
)

from src.routes.depends.repo.agent_event_repo_depend import (
    agent_event_repo_depend,
)
from src.routes.http_response.responses import (
    ResponseMessage,
)
from src.schemas.event.event_input import UpdateEventInput
from src.usecases.event.update import UpdateEvent

from ._router import router


@router.patch(
    "/{event_id}",
    status_code=200,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def update(
    event_id: str,
    entity: UpdateEventInput,
    event_repo: IEventRepo = Depends(agent_event_repo_depend),
):
    try:
        update_event_usecase = UpdateEvent(event_repo)
        output = await update_event_usecase.execute(entity)
        return output.model_dump(mode="json")
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))
