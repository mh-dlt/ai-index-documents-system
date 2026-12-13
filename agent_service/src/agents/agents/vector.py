from langchain_core.tools import BaseTool

from src.agents.llm.provider import LLMProvider
from src.agents.prompts.campaign import (
    VECTOR_DATA_PROMPT,
)
from src.agents.prompts.documents import (
    DOCUMENT_VECTOR_PROMPT,
)
from src.agents.schemas.campaign import VectorDataSchema
from src.agents.schemas.context import AgentContext
from src.agents.schemas.documents import DocumentVectorSchema


class VectorDataAgent:

    name = "vector-data"

    def __init__(
        self,
        llm: LLMProvider,
    ):

        self.llm = llm

    async def run(
        self,
        context: AgentContext,
        tools: list[BaseTool] | None = None,
    ) -> VectorDataSchema | DocumentVectorSchema:

        if tools is None:
            tools = []

        if context.file_text:
            model = self.llm.structured(DocumentVectorSchema)
            messages = [
                {
                    "role": "system",
                    "content": DOCUMENT_VECTOR_PROMPT,
                },
                {
                    "role": "user",
                    "content": (
                        f"document: {context.file_name}\n"
                        f"document_text: {context.file_text}"
                    ),
                },
            ]
        else:
            model = self.llm.structured(VectorDataSchema)
            content = (
                f"title: {context.campaign.title}\n"
                f"description: {context.campaign.description}\n"
                f"category: {context.campaign.category}\n"
                f"original_keywords: { ' | '.join(context.campaign.keywords) }\n"
                f"enhanced_keywords: { ' | '.join(context.campaign.enhanced_keywords) }\n"
            )
            messages = [
                {
                    "role": "system",
                    "content": VECTOR_DATA_PROMPT,
                },
                {
                    "role": "user",
                    "content": content,
                },
            ]

        response = await model.ainvoke(messages)

        return response
