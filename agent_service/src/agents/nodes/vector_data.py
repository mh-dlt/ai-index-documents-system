from shared.dto.enums import AgentEventType, CampaignPipeline
from shared.usecases.campaign.vector import VectorService
from src.agents.agents.vector import VectorDataAgent
from src.agents.context.manager import ContextManager
from src.agents.state import AgentState
from src.usecases.campaign.campaign import CampaignService


def create_vector_data_node(
    agent: VectorDataAgent,
    context_manager: ContextManager,
    campaign_service: CampaignService,
    vector_service: VectorService,
    next_agent: str | None,
):

    async def node(state: AgentState) -> dict:
        campaign = await campaign_service.get_by_id(state.get("campaign_id"))
        pipeline = state.get("pipeline") or CampaignPipeline.FULL

        file_name = state.get("file_name")
        file_id = state.get("file_id")
        file_chunks = state.get("file_chunks") or []
        chunk_index = state.get("chunk_index") or 0

        file_text = (
            file_chunks[chunk_index]
            if chunk_index < len(file_chunks)
            else None
        )

        context = context_manager.build_context(
            campaign=campaign,
            file_text=file_text,
            file_name=file_name,
        )

        try:
            data = await agent.run(context)
        except Exception:
            data = None

        event = AgentEventType.AGENT_COMPLETED if data else AgentEventType.AGENT_FAILED

        if data:
            try:
                # Chunks are keyed by the file record, so two documents with
                # the same name never overwrite each other's points.
                point_id = (
                    f"{campaign.id}:{file_id}:{chunk_index}"
                    if file_text is not None
                    else None
                )
                await vector_service.index(
                    campaign,
                    data.search_text,
                    point_id,
                    file_id=file_id,
                    file_name=file_name,
                )
            except Exception:
                event = AgentEventType.AGENT_FAILED

        if file_text is not None and chunk_index + 1 < len(file_chunks):
            return {
                "event": event,
                "next_agent": agent.name,
                "chunk_index": chunk_index + 1,
            }

        # An info run is over once the campaign point is re-indexed; only the
        # full and documents pipelines go on to walk the files.
        following = None if pipeline == CampaignPipeline.INFO else next_agent

        return {
            "event": event,
            "next_agent": following,
            "chunk_index": 0,
            "file_chunks": [],
        }

    return node
