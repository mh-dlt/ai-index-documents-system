from shared.infra.exceptions.exceptions import (
    AppBaseException,
    OperationFailureException,
)

from src.repo.interface.chat.i_message_repo import (
    IMessageRepo,
)


class DeleteMessage:

    def __init__(
        self,
        message_repo: IMessageRepo,
    ):
        self.message_repo = message_repo

    async def execute(
        self,
        message_id: str,
    ) -> bool:

        try:
            return await self.message_repo.delete_by_id(message_id)
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")
