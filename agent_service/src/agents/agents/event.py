from src.agents.llm.provider import LLMProvider
from src.agents.prompts.event import EVENT_MESSAGE_PROMPT
from src.agents.schemas.context import AgentContext
from src.agents.schemas.event import EventMessageSchema


class EventMessageAgent:

    name = "event-message"

    def __init__(
        self,
        llm: LLMProvider,
    ):

        self.llm = llm

    async def run(
        self,
        context: AgentContext,
    ) -> EventMessageSchema:

        model = self.llm.structured(EventMessageSchema)

        messages = [
            {
                "role": "system",
                "content": EVENT_MESSAGE_PROMPT,
            },
            {
                "role": "user",
                "content": (
                    f"agent: {context.agent}\n"
                    f"event_type: {context.event.value}\n"
                    f"campaign_title: {context.campaign.title if context.campaign else None}\n"
                    f"campaign_category: {context.campaign.category if context.campaign else None}\n"
                ),
            },
        ]

        response = await model.ainvoke(messages)

        return response
