from shared.dto.enums import AgentEventType
from shared.dto.schemas.campaign.file import FileModel
from shared.repo.interface.campaign.Ifile_repo import IFileRepo
from shared.schemas.filter.file_filter_criteria import FileFilterCriteria
from shared.usecases.campaign.vector import VectorService
from src.agents.agents.documents import DocumentsAgent
from src.agents.state import AgentState
from src.agents.tools.documents import (
    chunk_text,
    create_document_tools,
)
from src.agents.workspace.manager import WorkspaceManager


def create_documents_node(
    agent: DocumentsAgent,
    workspace: WorkspaceManager,
    file_repo: IFileRepo,
    vector_service: VectorService,
    next_agent: str | None,
):

    async def node(state: AgentState) -> dict:

        campaign_id = state.get("campaign_id")

        # Pending files are the unprocessed records of the file table,
        # not the object listing.
        files = await file_repo.get_by_campaign_id(
            campaign_id,
            FileFilterCriteria(is_done=False),
        )

        if not files:
            return {
                "next_agent": None,
                "event": AgentEventType.AGENT_COMPLETED,
            }

        file: FileModel = files[0]

        # The file is being reprocessed, so its old chunks go first: the
        # vector table must never describe content that is already gone.
        await vector_service.remove_file(str(campaign_id), str(file.id))

        try:
            tools = create_document_tools(campaign_id, workspace, agent.llm)
            result = await agent.run(file.name, tools)
        except Exception as ex:
            result = None

        event = AgentEventType.AGENT_COMPLETED if result else AgentEventType.AGENT_FAILED

        # The record tracks the attempt, the state carries its id.
        await file_repo.update(
            FileModel(
                id=file.id,
                campaign_id=file.campaign_id,
                name=file.name,
                is_proccessed=True,
            )
        )

        if result and result.text:
            return {
                "event": event,
                "next_agent": next_agent,
                "file_id": str(file.id),
                "file_name": file.name,
                "file_chunks": chunk_text(result.text),
                "chunk_index": 0,
            }

        return {
            "event": event,
            "next_agent": agent.name,
            "file_id": str(file.id),
            "file_chunks": [],
            "chunk_index": 0,
        }

    return node