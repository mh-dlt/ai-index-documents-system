from datetime import UTC, datetime
from typing import ClassVar

from beanie import Document, PydanticObjectId
from pydantic import Field
from shared.dto.enums import MessageRole
from shared.infra.utils.convert_id import (
    convert_database_id,
)

from src.schemas.filter.message_filter_criteria import (
    MessageFilterCriteria,
)


class MessageCollection(Document):
    conversation_id: PydanticObjectId
    message: str
    role: MessageRole
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    class Settings:
        name: ClassVar = "messages"
        
        
    @classmethod
    def create_filter_query(
        cls,
        criteria: MessageFilterCriteria | None = None,
    ):
        
        query = {}
        
        if criteria.conversation_id:
            query[str(cls.conversation_id)] = convert_database_id(criteria.conversation_id)
                    
        return query

