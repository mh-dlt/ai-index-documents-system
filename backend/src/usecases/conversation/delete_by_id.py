from shared.infra.exceptions.exceptions import (
    AppBaseException,
    OperationFailureException,
)

from src.repo.interface.chat.i_conversation_repo import (
    IConversationRepo,
)
from src.repo.interface.chat.i_message_repo import (
    IMessageRepo,
)


class DeleteConversation:

    def __init__(
        self,
        conversation_repo: IConversationRepo,
        message_repo: IMessageRepo,
    ):
        self.conversation_repo = conversation_repo
        self.message_repo = message_repo

    async def execute(
        self,
        conversation_id: str,
    ) -> bool:

        try:
            await self.message_repo.delete_all(conversation_id)
            return await self.conversation_repo.delete_by_id(conversation_id)
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")
