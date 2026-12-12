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
from src.usecases.event.delete_all import DeleteEvents

from ._router import router


@router.delete(
    "/all",
    status_code=200,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def delete_all(
    event_repo: IEventRepo = Depends(agent_event_repo_depend),
):
    try:
        delete_all_events_usecase = DeleteEvents(event_repo)
        return await delete_all_events_usecase.execute()
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))
