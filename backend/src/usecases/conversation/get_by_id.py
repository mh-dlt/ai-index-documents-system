from shared.infra.exceptions.exceptions import (
    AppBaseException,
    OperationFailureException,
)

from src.dto.schemas.chat.chat_model import (
    ConversationModel,
)
from src.repo.interface.chat.i_conversation_repo import (
    IConversationRepo,
)


class GetConversation:

    def __init__(
        self,
        conversation_repo: IConversationRepo,
    ):
        self.conversation_repo = conversation_repo

    async def execute(
        self,
        conversation_id: str,
    ) -> ConversationModel:

        try:
            return await self.conversation_repo.get_by_id(conversation_id)
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")
