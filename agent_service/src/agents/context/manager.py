from shared.dto.enums import AgentEventType
from shared.dto.schemas.campaign.campaign import (
    CampaignModel,
)
from src.agents.schemas.context import AgentContext


class ContextManager:

    def build_context(
        self,
        agent: str | None = None,
        event: AgentEventType | None = None,
        campaign: CampaignModel | None = None,
        file_text: str | None = None,
    ) -> AgentContext:

        return AgentContext(
            agent=agent,
            event=event,
            campaign=campaign,
            file_text=file_text,
        )
