from src.agents.schemas.context import AgentContext
from src.dto.schemas.chat.chat_model import MessageModel


class ContextManager:

    def build_context(
        self,
        history: list[MessageModel],
        message: str,
    ) -> AgentContext:

        return AgentContext(
            history=history,
            message=message,
        )
