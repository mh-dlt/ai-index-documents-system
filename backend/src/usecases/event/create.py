from shared.dto.schemas.campaign.event import EventModel
from shared.infra.exceptions.exceptions import (
    AppBaseException,
    OperationFailureException,
)
from shared.repo.interface.campaign.i_event_repo import (
    IEventRepo,
)

from src.schemas.event.event_input import CreateEventInput


class CreateEvent:

    def __init__(
        self,
        event_repo: IEventRepo,
    ):
        self.event_repo = event_repo

    async def execute(
        self,
        entity: CreateEventInput,
    ) -> EventModel:

        try:
            event_model: EventModel = EventModel.model_validate(entity, from_attributes=True)
            return await self.event_repo.create(event_model)
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")
