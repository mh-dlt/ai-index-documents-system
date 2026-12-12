from shared.dto.enums import CampaignPipeline
from shared.infra.schemas.broker.nats import NatsClient

from src.gateway.internal.interface.i_agent_service import (
    IAgentService,
)


class AgentBrokerService(IAgentService):

    def __init__(
        self,
        client: NatsClient,
    ):
        self.client = client
        self.check_point = "status_code"

    async def register_ad(
        self,
        campaign_id: str,
        pipeline: CampaignPipeline,
    ) -> dict:
        
        try: 
            await self.client.broker.publish(
                message={
                    "campaign_id": campaign_id,
                    "pipeline": pipeline.value,
                },
                subject="agent_service.campaign.register-campaign",
            )
            
            return True
        except Exception as ex:
            return False