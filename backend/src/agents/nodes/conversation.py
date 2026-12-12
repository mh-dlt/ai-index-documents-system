from src.agents.state import AgentState
from src.repo.interface.chat.i_conversation_repo import (
    IConversationRepo,
)
from src.usecases.conversation.create import (
    CreateConversation,
)


def create_conversation_node(
    conversation_repo: IConversationRepo,
):

    async def node(state: AgentState) -> dict:

        conversation_id = state.get("conversation_id")

        if conversation_id:
            return {}

        create_conversation_usecase = CreateConversation(conversation_repo)
        conversation = await create_conversation_usecase.execute()

        return {
            "new_conversation": True,
            "conversation_id": str(conversation.id),
        }

    return node
