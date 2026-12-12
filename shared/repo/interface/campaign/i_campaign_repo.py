from abc import ABC, abstractmethod

from shared.dto.schemas.campaign.campaign import CampaignModel
from shared.schemas.filter.base_filter_criteria import BaseFilterCriteria


class ICampaignRepo(ABC):

    @abstractmethod
    async def create(
        campaign: CampaignModel,
    ) -> CampaignModel:

        raise NotImplementedError

    @abstractmethod
    async def get_by_id(
        campaign_id: str,
    ) -> CampaignModel:

        raise NotImplementedError
    
    @abstractmethod
    async def update(
        campaign: CampaignModel,
    ) -> CampaignModel:

        raise NotImplementedError

    @abstractmethod
    async def delete_by_id(
        campaign_id: str,
    ) -> bool:
        
        raise NotImplementedError

    @abstractmethod
    async def get_all(
        criteria: BaseFilterCriteria | None = None,
    ) -> list[CampaignModel]:

        raise NotImplementedError
    
    @abstractmethod
    async def delete_all() -> bool:
        
        raise NotImplementedError