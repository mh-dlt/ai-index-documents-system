from shared.infra.exceptions.exceptions import (
    AppBaseException,
    OperationFailureException,
)

from src.dto.schemas.chat.chat_model import MessageModel
from src.repo.interface.chat.i_message_repo import (
    IMessageRepo,
)
from src.schemas.filter.message_filter_criteria import (
    MessageFilterCriteria,
)


class GetMessages:

    def __init__(
        self,
        message_repo: IMessageRepo,
    ):
        self.message_repo = message_repo

    async def execute(
        self,
        criteria: MessageFilterCriteria,
    ) -> list[MessageModel]:

        try:
            return await self.message_repo.get_all(criteria)
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")
