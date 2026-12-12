from typing import TypedDict

from shared.dto.enums import AgentEventType, CampaignPipeline


class AgentState(TypedDict, total=False):
    campaign_id: str
    pipeline: CampaignPipeline
    agent: str | None = None
    event: AgentEventType | None = None
    next_agent: str | None = None
    file_id: str | None = None
    file_name: str | None = None
    file_chunks: list[str]
    chunk_index: int
