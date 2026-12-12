from src.agents.llm.provider import LLMProvider
from src.agents.prompts.chat import CHAT_PROMPT
from src.agents.schemas.chat import ChatSchema
from src.agents.schemas.context import AgentContext


class ChatAgent:

    name = "chat"

    def __init__(
        self,
        llm: LLMProvider,
    ):

        self.llm = llm

    async def run(
        self,
        context: AgentContext,
    ) -> ChatSchema:

        model = self.llm.structured(ChatSchema)

        messages = [
            {
                "role": "system",
                "content": CHAT_PROMPT,
            },
        ]
        messages.extend(
            {
                "role": message.role,
                "content": message.message,
            }
            for message in context.history
        )
        messages.append(
            {
                "role": "user",
                "content": context.message,
            }
        )

        response = await model.ainvoke(messages)

        return response
