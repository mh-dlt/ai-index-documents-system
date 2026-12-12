from shared.dto.enums import AgentEventType, CampaignPipeline
from shared.dto.schemas.campaign.campaign import CampaignModel
from src.agents.agents.documents import DocumentsAgent
from src.agents.agents.keywords import KeywordEnhancerAgent
from src.agents.state import AgentState

# The pipeline decides where the graph enters: a campaign edit starts at the
# enhancer, a document change starts at the documents agent.
FIRST_AGENT = {
    CampaignPipeline.FULL: KeywordEnhancerAgent.name,
    CampaignPipeline.INFO: KeywordEnhancerAgent.name,
    CampaignPipeline.DOCUMENTS: DocumentsAgent.name,
}


def init_state(
    campaign: CampaignModel,
    pipeline: CampaignPipeline = CampaignPipeline.FULL,
) -> AgentState:

    agent = FIRST_AGENT[pipeline]

    return {
        "campaign_id": campaign.id,
        "pipeline": pipeline,
        "agent": agent,
        "event": AgentEventType.AGENT_STARTED,
        "next_agent": agent,
    }
