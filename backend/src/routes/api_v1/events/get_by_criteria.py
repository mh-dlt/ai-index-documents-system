from fastapi import Depends, HTTPException, Query
from shared.infra.exceptions.exceptions import (
    AppBaseException,
)
from shared.repo.interface.campaign.i_event_repo import (
    IEventRepo,
)
from shared.schemas.filter.event_filter_criteria import (
    EventFilterCriteria,
)

from src.routes.depends.repo.agent_event_repo_depend import (
    agent_event_repo_depend,
)
from src.routes.http_response.responses import (
    ResponseMessage,
)
from src.usecases.event.get_by_criteria import GetEvents

from ._router import router


@router.get(
    "",
    status_code=200,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def get_by_criteria(
    criteria: EventFilterCriteria | None = Query(),
    event_repo: IEventRepo = Depends(agent_event_repo_depend),
):
    try:
        get_events_usecase = GetEvents(event_repo)
        outputs_list = await get_events_usecase.execute(criteria)
        return [ output.model_dump(mode="json") for output in outputs_list ]
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))
