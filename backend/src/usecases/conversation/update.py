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
from src.schemas.chat.chat_input import (
    UpdateConversationInput,
)


class UpdateConversation:

    def __init__(
        self,
        conversation_repo: IConversationRepo,
    ):
        self.conversation_repo = conversation_repo

    async def execute(
        self,
        entity: UpdateConversationInput,
    ) -> ConversationModel:

        try:
            conversation_model: ConversationModel = ConversationModel.model_validate(entity, from_attributes=True)
            return await self.conversation_repo.update(conversation_model)
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")
