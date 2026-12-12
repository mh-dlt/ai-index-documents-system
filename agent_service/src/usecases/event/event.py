from shared.dto.schemas.campaign.event import EventModel
from shared.repo.interface.campaign.i_event_repo import (
    IEventRepo,
)


class EventService:

    def __init__(
        self,
        event_repo: IEventRepo,
    ):

        self.event_repo = event_repo

    async def record(
        self,
        event: EventModel,
    ) -> EventModel:

        return await self.event_repo.create(event)
