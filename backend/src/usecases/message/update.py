from shared.infra.exceptions.exceptions import (
    AppBaseException,
    OperationFailureException,
)
from shared.infra.utils.convert_id import (
    convert_database_id,
)

from src.dto.schemas.chat.chat_model import MessageModel
from src.repo.interface.chat.i_message_repo import (
    IMessageRepo,
)
from src.schemas.chat.chat_input import MessageInput


class UpdateMessage:

    def __init__(
        self,
        message_repo: IMessageRepo,
    ):
        self.message_repo = message_repo

    async def execute(
        self,
        entity: MessageInput,
    ) -> MessageModel:

        try:
            message_model: MessageModel = MessageModel(
                id=convert_database_id(entity.message_id),
                conversation_id=convert_database_id(entity.conversation_id),
                message=entity.user_prompt,
                role=entity.role,
            )
            return await self.message_repo.update(message_model)
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")
