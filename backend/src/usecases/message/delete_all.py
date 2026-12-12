from shared.infra.exceptions.exceptions import (
    AppBaseException,
    OperationFailureException,
)

from src.repo.interface.chat.i_message_repo import (
    IMessageRepo,
)


class DeleteMessages:

    def __init__(
        self,
        message_repo: IMessageRepo,
    ):
        self.message_repo = message_repo

    async def execute(
        self,
        conversation_id: str,
    ) -> bool:

        try:
            return await self.message_repo.delete_all(conversation_id)
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")
