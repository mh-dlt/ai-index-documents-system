from langgraph.graph import END, START, StateGraph

from shared.repo.interface.campaign.Ifile_repo import IFileRepo
from shared.usecases.campaign.vector import VectorService
from src.agents.agents.documents import DocumentsAgent
from src.agents.agents.event import EventMessageAgent
from src.agents.agents.keywords import KeywordEnhancerAgent
from src.agents.agents.vector import VectorDataAgent
from src.agents.context.manager import ContextManager
from src.agents.nodes.documents import (
    create_documents_node,
)
from src.agents.nodes.event import create_event_node
from src.agents.nodes.keyword import create_keywords_node
from src.agents.nodes.vector_data import (
    create_vector_data_node,
)
from src.agents.state import AgentState
from src.agents.workspace.manager import WorkspaceManager
from src.usecases.campaign.campaign import CampaignService
from src.usecases.event.event import EventService

EVENT_NODE = "event"


def route_to_agent(state: AgentState) -> str:
    return state.get("agent") or END

def build_graph(
    llm,
    campaign_service: CampaignService,
    vector_service: VectorService,
    event_service: EventService,
    workspace: WorkspaceManager,
    file_repo: IFileRepo,
):

    context_manager = ContextManager()
    graph = StateGraph(AgentState)

    event_agent = EventMessageAgent(llm)
    keywords_agent = KeywordEnhancerAgent(llm)
    vector_agent = VectorDataAgent(llm)
    documents_agent = DocumentsAgent(llm)

    graph.add_node(
        EVENT_NODE,
        create_event_node(
            event_agent,
            context_manager,
            campaign_service,
            event_service,
        ),
    )
    graph.add_node(
        keywords_agent.name,
        create_keywords_node(
            keywords_agent,
            context_manager,
            campaign_service,
            next_agent=vector_agent.name,
        ),
    )
    graph.add_node(
        vector_agent.name,
        create_vector_data_node(
            vector_agent,
            context_manager,
            campaign_service,
            vector_service,
            next_agent=documents_agent.name,
        ),
    )
    graph.add_node(
        documents_agent.name,
        create_documents_node(
            documents_agent,
            workspace,
            file_repo,
            vector_service,
            next_agent=vector_agent.name,
        ),
    )

    graph.add_edge(START, EVENT_NODE)
    graph.add_conditional_edges(
        EVENT_NODE,
        route_to_agent,
        {
            keywords_agent.name: keywords_agent.name,
            vector_agent.name: vector_agent.name,
            documents_agent.name: documents_agent.name,
            END: END,
        },
    )
    graph.add_edge(
        keywords_agent.name,
        EVENT_NODE
    )
    graph.add_edge(
        vector_agent.name,
        EVENT_NODE,
    )
    graph.add_edge(
        documents_agent.name,
        EVENT_NODE,
    )

    return graph.compile()
