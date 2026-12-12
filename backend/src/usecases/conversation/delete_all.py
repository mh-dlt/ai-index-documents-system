from shared.infra.exceptions.exceptions import (
    AppBaseException,
    OperationFailureException,
)

from src.repo.interface.chat.i_conversation_repo import (
    IConversationRepo,
)


class DeleteConversations:

    def __init__(
        self,
        conversation_repo: IConversationRepo,
    ):
        self.conversation_repo = conversation_repo

    async def execute(
        self,
    ) -> bool:

        try:
            return await self.conversation_repo.delete_all()
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")
