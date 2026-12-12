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
from src.schemas.event.event_input import CreateEventInput
from src.usecases.event.create import CreateEvent

from ._router import router


@router.post(
    "",
    status_code=201,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def create(
    entity: CreateEventInput,
    event_repo: IEventRepo = Depends(agent_event_repo_depend),
):
    try:
        create_event_usecase = CreateEvent(event_repo)
        output = await create_event_usecase.execute(entity)
        return output.model_dump(mode="json")
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))
