from datetime import UTC, datetime

from beanie import PydanticObjectId
from pydantic import ConfigDict, Field

from shared.infra.utils.custom_base_model import (
    CustomBaseModel,
)


class FileModel(CustomBaseModel):

    id: int | PydanticObjectId | None = None
    campaign_id: int | PydanticObjectId | None = None
    name: str | None = None
    is_proccessed: bool | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    model_config = ConfigDict(
        extra='allow',
    )