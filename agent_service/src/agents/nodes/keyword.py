from shared.dto.enums import AgentEventType
from src.agents.agents.keywords import KeywordEnhancerAgent
from src.agents.context.manager import ContextManager
from src.agents.state import AgentState
from src.usecases.campaign.campaign import CampaignService


def create_keywords_node(
    agent: KeywordEnhancerAgent,
    context_manager: ContextManager,
    campaign_service: CampaignService,
    next_agent: str | None,
):

    async def node(state: AgentState) -> dict:
        campaign = await campaign_service.get_by_id(state.get("campaign_id"))
        context = context_manager.build_context(campaign=campaign)

        try:
            result = await agent.run(context=context)
        except Exception:
            result = None

        event = AgentEventType.AGENT_COMPLETED if result else AgentEventType.AGENT_FAILED

        if result:
            try:
                campaign.enhanced_keywords = result.keywords
                await campaign_service.update(campaign)
            except Exception:
                event = AgentEventType.AGENT_FAILED

        return {
            "event": event,
            "next_agent": next_agent,
        }

    return node
