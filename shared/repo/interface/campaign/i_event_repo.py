from abc import ABC, abstractmethod

from shared.dto.schemas.campaign.event import EventModel
from shared.schemas.filter.event_filter_criteria import EventFilterCriteria


class IEventRepo(ABC):
    
    @abstractmethod
    async def create(
        document: EventModel,
    ) -> EventModel:

        raise NotImplementedError

    @abstractmethod
    async def get_by_id(
        document_id: str,
    ) -> EventModel:

        raise NotImplementedError

    @abstractmethod
    async def update(
        document: EventModel,
    ) -> EventModel:

        raise NotImplementedError

    @abstractmethod
    async def delete_by_id(
        document_id: str,
    ) -> bool:

        raise NotImplementedError
    
    @abstractmethod
    async def get_all(
        criteria: EventFilterCriteria,
    ) -> list[EventModel]:

        raise NotImplementedError

    @abstractmethod
    async def delete_all() -> bool:

        raise NotImplementedError
    @abstractmethod
    async def delete_by_campaign(
        criteria: EventFilterCriteria,
    ) -> bool:

        raise NotImplementedError
