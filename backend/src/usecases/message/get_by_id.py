from shared.infra.exceptions.exceptions import (
    AppBaseException,
    OperationFailureException,
)

from src.dto.schemas.chat.chat_model import MessageModel
from src.repo.interface.chat.i_message_repo import (
    IMessageRepo,
)


class GetMessage:

    def __init__(
        self,
        message_repo: IMessageRepo,
    ):
        self.message_repo = message_repo

    async def execute(
        self,
        message_id: str,
    ) -> MessageModel:

        try:
            return await self.message_repo.get_by_id(message_id)
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")
