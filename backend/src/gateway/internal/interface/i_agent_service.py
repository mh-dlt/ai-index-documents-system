from abc import ABC, abstractmethod

from shared.dto.enums import CampaignPipeline


class IAgentService(ABC):

    @abstractmethod
    async def register_ad(
        self,
        campaign_id: str,
        pipeline: CampaignPipeline,
    ) -> dict:
        
        raise NotImplementedError
