from shared.infra.exceptions.exceptions import (
    AppBaseException,
    OperationFailureException,
)
from shared.repo.interface.campaign.i_event_repo import (
    IEventRepo,
)


class DeleteEvent:

    def __init__(
        self,
        event_repo: IEventRepo,
    ):
        self.event_repo = event_repo

    async def execute(
        self,
        event_id: str,
    ) -> bool:

        try:
            return await self.event_repo.delete_by_id(event_id)
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")
