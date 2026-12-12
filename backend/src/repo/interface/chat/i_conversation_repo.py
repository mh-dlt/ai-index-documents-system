from abc import ABC, abstractmethod

from shared.schemas.filter.base_filter_criteria import (
    BaseFilterCriteria,
)

from src.dto.schemas.chat.chat_model import (
    ConversationModel,
)


class IConversationRepo(ABC):

    @abstractmethod
    async def create(
        conversation: ConversationModel,
    ) -> ConversationModel:
        
        raise NotImplementedError

    @abstractmethod
    async def get_by_id(
        conversation_id: str,
    ) -> ConversationModel:
        
        raise NotImplementedError

    @abstractmethod
    async def update(
        conversation: ConversationModel,
    ) -> ConversationModel:
        
        raise NotImplementedError

    @abstractmethod
    async def delete_by_id(
        conversation_id: str,
    ) -> bool:
        
        raise NotImplementedError

    @abstractmethod
    async def get_all(
        criteria: BaseFilterCriteria | None = None,
    ) -> list[ConversationModel]:
        
        raise NotImplementedError

    @abstractmethod
    async def delete_all() -> bool:
        
        raise NotImplementedError