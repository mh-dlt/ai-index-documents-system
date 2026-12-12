from datetime import UTC, datetime

from beanie import PydanticObjectId
from pydantic import Field
from shared.dto.enums import MessageRole
from shared.infra.utils.custom_base_model import (
    CustomBaseModel,
)


class ConversationModel(CustomBaseModel):
    id: PydanticObjectId | int | None = None
    title: str | None = None
    ads: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class MessageModel(CustomBaseModel):
    id: PydanticObjectId | int | None = None
    conversation_id: PydanticObjectId | int
    message: str
    role: MessageRole
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
