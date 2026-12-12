import asyncio

from fastapi import Depends, WebSocket, WebSocketDisconnect
from shared.repo.interface.campaign.i_event_repo import (
    IEventRepo,
)
from shared.schemas.filter.event_filter_criteria import (
    EventFilterCriteria,
)

from src.routes.depends.repo.agent_event_repo_depend import (
    agent_event_repo_depend,
)
from src.usecases.event.get_by_criteria import GetEvents

from ._router import router

POLL_INTERVAL_SECONDS = 0.5

@router.websocket("/ws")
async def stream_events(
    websocket: WebSocket,
    event_repo: IEventRepo = Depends(agent_event_repo_depend),
):
    # A bad or missing filter must never reject the socket: fall back to
    # a criteria that still connects, so the client keeps its stream.
    try:
        criteria = EventFilterCriteria.model_validate(websocket.query_params)
    except Exception:
        criteria = EventFilterCriteria(campaign_id="")

    await websocket.accept()
    get_events_usecase = GetEvents(event_repo)

    try:
        while True:
            for event in await get_events_usecase.execute(criteria):
                await websocket.send_json(
                    {
                        "type": "event",
                        "event": event.model_dump(mode="json"),
                    }
                )

            await asyncio.sleep(POLL_INTERVAL_SECONDS)

    except WebSocketDisconnect:
        return
