from langgraph.graph import END, START, StateGraph
from shared.usecases.campaign.vector import VectorService

from src.agents.agents.chat import ChatAgent
from src.agents.context.manager import ContextManager
from src.agents.llm.factory import create_llm
from src.agents.nodes.chat import create_chat_node
from src.agents.nodes.conversation import (
    create_conversation_node,
)
from src.agents.state import AgentState
from src.repo.interface.chat.i_conversation_repo import (
    IConversationRepo,
)
from src.repo.interface.chat.i_message_repo import (
    IMessageRepo,
)


def build_graph(
    vector_service: VectorService,
    conversation_repo: IConversationRepo,
    message_repo: IMessageRepo,
):

    llm = create_llm()
    graph = StateGraph(AgentState)

    chat_agent = ChatAgent(llm)
    context_manager = ContextManager()

    graph.add_node(
        "conversation",
        create_conversation_node(
            conversation_repo
        ),
    )

    graph.add_node(
        "chat",
        create_chat_node(
            chat_agent,
            context_manager,
            vector_service,
            message_repo,
            conversation_repo,
        ),
    )

    graph.add_edge(START, "conversation")
    graph.add_edge("conversation", "chat")
    graph.add_edge("chat", END)

    return graph.compile()
