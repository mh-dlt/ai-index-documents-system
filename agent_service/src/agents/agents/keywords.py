from langchain_core.tools import BaseTool

from src.agents.llm.provider import LLMProvider
from src.agents.prompts.campaign import (
    KEYWORD_ENHANCEMENT_PROMPT,
)
from src.agents.schemas.campaign import (
    KeywordEnhancementSchema,
)
from src.agents.schemas.context import AgentContext


class KeywordEnhancerAgent:

    name = "keyword-enhancer"

    def __init__(
        self,
        llm: LLMProvider,
    ):

        self.llm = llm

    async def run(
        self,
        context: AgentContext,
        tools: list[BaseTool] | None = None,
    ) -> KeywordEnhancementSchema:

        if tools is None:
            tools = []
        model = self.llm.structured(KeywordEnhancementSchema)

        messages = [
            {
                "role": "system",
                "content": KEYWORD_ENHANCEMENT_PROMPT,
            },
            {
                "role": "user",
                "content": (
                    f"Title: {context.campaign.title}\n"
                    f"Description: {context.campaign.description}\n"
                    f"Category: {context.campaign.category}\n"
                    f"Keywords: { ' | '.join(context.campaign.keywords) }"
                )
            },
        ]
        response = await model.ainvoke(messages)

        return response
