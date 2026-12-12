from datetime import UTC, datetime

from pydantic import Field, field_serializer

from shared.infra.utils.custom_base_model import (
    CustomBaseModel,
)


class CampaignModel(CustomBaseModel):
    id: int | str | None = None
    title: str | None = None
    description: str | None = None
    category: str = "general"
    keywords: list[str] = Field(default_factory=list)
    enhanced_keywords: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    @field_serializer("created_at", "updated_at", when_used="json")
    def serialize_timestamps(self, value: datetime) -> str:
        if value.tzinfo is None:
            value = value.replace(tzinfo=UTC)

        return value.isoformat()
