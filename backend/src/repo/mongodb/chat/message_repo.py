import beanie.exceptions
from shared.infra.exceptions.exceptions import (
    EntityNotFoundError,
)
from shared.infra.utils.convert_id import (
    convert_database_id,
)
from shared.repo.mongodb._base import BaseRepository

from src.dto.schemas.chat.chat_model import MessageModel
from src.infra.database.mongodb.collections.chat.message import (
    MessageCollection,
)
from src.repo.interface.chat.i_message_repo import (
    IMessageRepo,
)
from src.schemas.filter.message_filter_criteria import (
    MessageFilterCriteria,
)


class MessageRepo(
    BaseRepository[MessageModel, MessageCollection],
    IMessageRepo,
):

    def __init__(self):
        super().__init__(
            model=MessageModel,
            document=MessageCollection,
        )
        
    async def get_all(
        self,
        criteria: MessageFilterCriteria,
    ) -> list[MessageModel]:

        try:
            query = MessageCollection.create_filter_query(criteria)
            documents = (
                await self.document.find(query)
                .skip(criteria.page * criteria.limit)
                .limit(criteria.limit)
                .sort(
                    self.document.id
                    if criteria.order == "asc"
                    else -self.document.id
                )
                .to_list()
            )
            return [
                self.model.model_validate(
                    d, from_attributes=True
                )
                for d in documents
            ]
        except beanie.exceptions.DocumentNotFound:
            raise EntityNotFoundError(
                status_code=404,
                message="document not found",
            )

    async def delete_all(
        self,
        conversation_id: str,
    ) -> bool:

        status = await self.document.find(
            self.document.conversation_id == convert_database_id(conversation_id)
        ).delete()

        return bool(status.deleted_count)

    async def delete_after(
        self,
        conversation_id: str,
        message_id: str,
    ) -> bool:

        status = await self.document.find(
            self.document.conversation_id == convert_database_id(conversation_id),
            self.document.id > convert_database_id(message_id),
        ).delete()

        return bool(status.deleted_count)
