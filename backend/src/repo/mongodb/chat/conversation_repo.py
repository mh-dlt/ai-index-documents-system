from shared.repo.mongodb._base import BaseRepository

from src.dto.schemas.chat.chat_model import (
    ConversationModel,
)
from src.infra.database.mongodb.collections.chat.conversation import (
    ConversationCollection,
)
from src.repo.interface.chat.i_conversation_repo import (
    IConversationRepo,
)


class ConversationRepo(
    BaseRepository[ConversationModel, ConversationCollection],
    IConversationRepo,
):

    def __init__(self):
        super().__init__(
            model=ConversationModel,
            document=ConversationCollection,
        )
