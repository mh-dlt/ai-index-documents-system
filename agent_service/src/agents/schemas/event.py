from pydantic import BaseModel, Field

from shared.dto.enums import AgentEventType
from shared.dto.schemas.campaign.campaign import (
    CampaignModel,
)


class EventContext(BaseModel):
    event_type: AgentEventType
    agent: str
    campaign: CampaignModel | None = None
    details: dict = Field(default_factory=dict)


class EventMessageSchema(BaseModel):

    message: str = Field(
        description=(
            "One plain sentence, at most 25 words, describing what "
            "the agent just did or what went wrong."
        ),
    )
