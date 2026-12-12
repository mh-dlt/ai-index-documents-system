from datetime import UTC, datetime
from typing import ClassVar

from beanie import Document
from pydantic import Field


class CampaignCollection(Document):
    title: str
    description: str = ""
    category: str = "general"
    keywords: list[str] = Field(default_factory=list)
    enhanced_keywords: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    class Settings:
        name: ClassVar = "campaigns"