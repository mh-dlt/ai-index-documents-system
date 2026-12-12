from shared.dto.enums import AgentEventType
from shared.dto.schemas.campaign.event import EventModel
from src.agents.agents.event import EventMessageAgent
from src.agents.context.manager import ContextManager
from src.agents.state import AgentState
from src.usecases.campaign.campaign import CampaignService
from src.usecases.event.event import EventService


def create_event_node(
    agent: EventMessageAgent,
    context_manager: ContextManager,
    campaign_service: CampaignService,
    event_service: EventService,
):

    async def node(state: AgentState) -> dict:

        campaign = await campaign_service.get_by_id(state.get("campaign_id"))

        agent_name = state.get("agent")
        event = state.get("event") or AgentEventType.AGENT_FAILED
        next_agent = state.get("next_agent")

        context = context_manager.build_context(agent_name, event, campaign)

        result = await agent.run(context=context)

        await event_service.record(
            EventModel(
                campaign_id=campaign.id,
                agent=agent_name,
                event=event,
                message=result.message,
            ),
        )

        if next_agent and next_agent != agent_name:
            context = context_manager.build_context(next_agent, AgentEventType.AGENT_STARTED, campaign)
            result = await agent.run(context=context)
            await event_service.record(
                EventModel(
                    campaign_id=campaign.id,
                    agent=next_agent,
                    event=AgentEventType.AGENT_STARTED,
                    message=result.message,
                ),
            )

        return {
            "agent": next_agent,
        }

    return node
