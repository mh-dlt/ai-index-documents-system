from src.gateway.internal.interface.i_agent_service import (
    IAgentService,
)
from src.gateway.internal.nats.agent_service import (
    AgentBrokerService,
)
from src.infra.context.app_context import AppContext


def agent_service_depend() -> IAgentService:
    return AgentBrokerService(AppContext.broker_client)
