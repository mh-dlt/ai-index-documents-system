from datetime import UTC, datetime

from pydantic import Field

from shared.dto.enums import AgentEventType
from shared.infra.utils.custom_base_model import (
    CustomBaseModel,
)


class EventModel(CustomBaseModel):
    id: int | str | None = None
    campaign_id: int | str | None = None
    agent: str | None = None
    event: AgentEventType
    message: str | None = None
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )