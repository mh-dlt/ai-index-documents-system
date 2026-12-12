from shared.infra.exceptions.exceptions import (
    AppBaseException,
    OperationFailureException,
)
from shared.repo.interface.campaign.i_event_repo import (
    IEventRepo,
)


class DeleteEvents:

    def __init__(
        self,
        event_repo: IEventRepo,
    ):
        self.event_repo = event_repo

    async def execute(
        self,
    ) -> bool:

        try:
            return await self.event_repo.delete_all()
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")
