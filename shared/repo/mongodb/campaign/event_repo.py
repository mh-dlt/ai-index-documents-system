import beanie.exceptions

from shared.dto.schemas.campaign.event import (
    EventModel,
)
from shared.infra.database.mongodb.collections.event import (
    EventCollection,
)
from shared.infra.exceptions.exceptions import EntityNotFoundError
from shared.repo.interface.campaign.i_event_repo import (
    IEventRepo,
)
from shared.repo.mongodb._base import BaseRepository
from shared.schemas.filter.event_filter_criteria import EventFilterCriteria


class EventRepo(BaseRepository[EventModel, EventCollection], IEventRepo):
    
    def __init__(
        self,
    ):
        super().__init__(
            model=EventModel,
            document=EventCollection,
        )
        
        
    async def get_all(
        self,
        criteria: EventFilterCriteria,
    ) -> list[EventModel]:

        try:
            query = EventCollection.create_filter_query(criteria)
            documents = (
                await self.document.find(query)
                .skip(criteria.page * criteria.limit)
                .limit(criteria.limit)
                .sort(
                    self.document.id
                    if criteria.order == "asc"
                    else -self.document.id
                )
                .to_list()
            )
            return [
                self.model.model_validate(
                    d, from_attributes=True
                )
                for d in documents
            ]
        except beanie.exceptions.DocumentNotFound:
            raise EntityNotFoundError(
                status_code=404,
                message="document not found",
            )
    async def delete_by_campaign(
        self,
        criteria: EventFilterCriteria,
    ) -> bool:

        try:
            query = EventCollection.create_filter_query(criteria)
            await self.document.find(query).delete()
            return True
        except beanie.exceptions.DocumentNotFound:
            raise EntityNotFoundError(
                status_code=404,
                message="document not found",
            )
