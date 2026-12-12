from pydantic import BaseModel

from shared.dto.enums import AgentEventType
from shared.dto.schemas.campaign.campaign import (
    CampaignModel,
)


class AgentContext(BaseModel):
    agent: str | None = None
    event: AgentEventType | None = None
    campaign: CampaignModel | None = None
    file_name: str | None = None
    file_text: str | None = None
