from pydantic import Field
from shared.dto.schemas.campaign.campaign import (
    CampaignModel,
)
from shared.infra.utils.custom_base_model import (
    CustomBaseModel,
)


class ChatOutput(CustomBaseModel):
    conversation_id: str | None = None
    title: str | None = None
    answer: str
    ads: list[CampaignModel] = Field(default_factory=list)
