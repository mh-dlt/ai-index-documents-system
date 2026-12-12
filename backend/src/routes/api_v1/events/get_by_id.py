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
from src.usecases.event.get_by_id import GetEvent

from ._router import router


@router.get(
    "/{event_id}",
    status_code=200,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def get_by_id(
    event_id: str,
    event_repo: IEventRepo = Depends(agent_event_repo_depend),
):
    try:
        get_event_usecase = GetEvent(event_repo)
        output = await get_event_usecase.execute(event_id)
        return output.model_dump(mode="json")
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))
