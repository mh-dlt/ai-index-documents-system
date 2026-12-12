from datetime import UTC, datetime
from typing import ClassVar

from beanie import Document, PydanticObjectId
from pydantic import Field

from shared.dto.enums import AgentEventType
from shared.infra.utils.convert_id import convert_database_id
from shared.schemas.filter.event_filter_criteria import EventFilterCriteria


class EventCollection(Document):
    campaign_id: PydanticObjectId
    agent: str
    event: AgentEventType
    message: str
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )

    class Settings:
        name: ClassVar = "agent_events"
        
    @classmethod
    def create_filter_query(
        cls,
        criteria: EventFilterCriteria,
    ):
        
        query = {}
        
        if criteria.campaign_id:
            query[str(cls.campaign_id)] = convert_database_id(criteria.campaign_id)
                    
        return query