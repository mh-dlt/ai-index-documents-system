from shared.dto.schemas.campaign.event import EventModel
from shared.infra.exceptions.exceptions import (
    AppBaseException,
    OperationFailureException,
)
from shared.repo.interface.campaign.i_event_repo import (
    IEventRepo,
)
from shared.schemas.filter.event_filter_criteria import (
    EventFilterCriteria,
)


class GetEvents:

    def __init__(
        self,
        event_repo: IEventRepo,
    ):
        self.event_repo = event_repo

    async def execute(
        self,
        criteria: EventFilterCriteria | None,
    ) -> list[EventModel]:

        try:
            return await self.event_repo.get_all(criteria)
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")
