from pydantic import BaseModel, Field
from shared.dto.enums import AgentEventType


class CreateEventInput(BaseModel):
    campaign_id: str | int | None = None
    agent: str | None = None
    event: AgentEventType
    message: str | None = Field(default=None, max_length=2000)


class UpdateEventInput(BaseModel):
    id: str
    campaign_id: str | int | None = None
    agent: str | None = None
    event: AgentEventType | None = None
    message: str | None = Field(default=None, max_length=2000)
