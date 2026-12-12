from abc import ABC, abstractmethod

from src.dto.schemas.chat.chat_model import MessageModel
from src.schemas.filter.message_filter_criteria import (
    MessageFilterCriteria,
)


class IMessageRepo(ABC):
    
    @abstractmethod
    async def create(
        message: MessageModel,
    ) -> MessageModel:
        
        raise NotImplementedError

    @abstractmethod
    async def get_by_id(
        message_id: str,
    ) -> MessageModel:
        
        raise NotImplementedError

    @abstractmethod
    async def update(
        message: MessageModel,
    ) -> MessageModel:
        
        raise NotImplementedError

    @abstractmethod
    async def delete_by_id(
        message_id: str,
    ) -> bool:
        
        raise NotImplementedError

    @abstractmethod
    async def get_all(
        criteria: MessageFilterCriteria | None = None,
    ) -> list[MessageModel]:
        
        raise NotImplementedError
    
    @abstractmethod
    async def delete_all(
        conversation_id: str,
    ) -> bool:
            
        raise NotImplementedError

    @abstractmethod
    async def delete_after(
        conversation_id: str,
        message_id: str,
    ) -> bool:
            
        raise NotImplementedError