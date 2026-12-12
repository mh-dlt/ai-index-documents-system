from enum import Enum


class Environment(str, Enum):
    dev = "dev"
    test = "test"
    prod = "prod"

class MessageRole(str, Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


class AgentEventType(str, Enum):
    AGENT_STARTED = "agent_started"
    AGENT_COMPLETED = "agent_completed"
    AGENT_FAILED = "agent_failed"


class CampaignPipeline(str, Enum):
    # Creation runs the whole graph: keywords, vectors and the documents.
    FULL = "full"
    # Campaign fields changed: only the enhancer and the campaign point.
    INFO = "info"
    # Documents changed: only the changed files and their chunks.
    DOCUMENTS = "documents"