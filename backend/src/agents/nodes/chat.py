from shared.usecases.campaign.vector import VectorService

from src.agents.agents.chat import ChatAgent
from src.agents.context.manager import ContextManager
from src.agents.state import AgentState
from src.repo.interface.chat.i_conversation_repo import (
    IConversationRepo,
)
from src.repo.interface.chat.i_message_repo import (
    IMessageRepo,
)
from src.schemas.chat.chat_input import (
    MessageInput,
    UpdateConversationInput,
)
from src.schemas.filter.message_filter_criteria import (
    MessageFilterCriteria,
)

# from src.usecases.conversation.get_by_id import (
#     GetConversation,
# )
from src.usecases.conversation.update import (
    UpdateConversation,
)
from src.usecases.message.create import CreateMessage
from src.usecases.message.delete_after_id import (
    DeleteAfterId,
)
from src.usecases.message.get_by_criteria import GetMessages

MAX_ADS = 5


def create_chat_node(
    agent: ChatAgent,
    context_manager: ContextManager,
    vector_service: VectorService,
    message_repo: IMessageRepo,
    conversation_repo: IConversationRepo,
):

    async def node(state: AgentState) -> dict:

        new_conversation = state.get("new_conversation")
        conversation_id = state.get("conversation_id")
        message_id = state.get("message_id")
        message = state.get("user_prompt")

        # get_conversation_usecase = GetConversation(conversation_repo)
        # conversation = await get_conversation_usecase.execute(conversation_id)

        get_messages_usecase = GetMessages(message_repo)
        create_message_usecase = CreateMessage(message_repo)
        delete_after_id_usecase = DeleteAfterId(message_repo)
        
        history = await get_messages_usecase.execute(
            MessageFilterCriteria(
                conversation_id=conversation_id,
            )
        )

        await create_message_usecase.execute(
            MessageInput(
                conversation_id=conversation_id,
                user_prompt=message,
            )
        )
        
        if message_id:
            await delete_after_id_usecase.execute(conversation_id, message_id)
        
        context = context_manager.build_context(history, message)
        result = await agent.run(context)

        await create_message_usecase.execute(
            MessageInput(
                conversation_id=conversation_id,
                user_prompt=result.answer,
                role="assistant",
            )
        )

        ads = []
        if result.search_text:
            matches = await vector_service.search(result.search_text, MAX_ADS)
            for campaign_id, _ in matches:
                ads.append(campaign_id)

        # conversation.ads = ads
        # update_conversation_usecase.execute()

        title = None
        if new_conversation and result.title:
            update_conversation_usecase = UpdateConversation(conversation_repo)
            await update_conversation_usecase.execute(
                UpdateConversationInput(
                    id=conversation_id,
                    title=result.title,
                )
            )
            title = result.title

        return {
            "title": title,
            "answer": result.answer,
            "ads": ads,
        }

    return node
