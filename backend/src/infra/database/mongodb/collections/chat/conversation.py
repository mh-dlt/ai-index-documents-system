from datetime import UTC, datetime
from typing import ClassVar

from beanie import Document
from pydantic import Field


class ConversationCollection(Document):
    title: str | None = None
    ads: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    class Settings:
        name: ClassVar = "conversations"
