from shared.repo.interface.campaign.i_event_repo import (
    IEventRepo,
)
from shared.repo.mongodb.campaign.event_repo import (
    EventRepo,
)


def agent_event_repo_depend() -> IEventRepo:
    return EventRepo()
