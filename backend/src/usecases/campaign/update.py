from shared.dto.schemas.campaign.campaign import (
    CampaignModel,
)
from shared.infra.exceptions.exceptions import (
    AppBaseException,
    OperationFailureException,
)
from shared.repo.interface.campaign.i_campaign_repo import (
    ICampaignRepo,
)
from shared.repo.interface.campaign.i_event_repo import (
    IEventRepo,
)
from shared.schemas.filter.event_filter_criteria import (
    EventFilterCriteria,
)

from src.schemas.campaign.campaign_input import (
    UpdateCampaignInput,
)


def _fields_changed(
    existing: CampaignModel,
    updated: CampaignModel,
) -> bool:

    return (
        existing.title != updated.title
        or existing.description != updated.description
        or existing.category != updated.category
        or existing.keywords != updated.keywords
    )


class UpdateCampaign:

    def __init__(
        self,
        campaign_repo: ICampaignRepo,
        event_repo: IEventRepo,
    ):
        self.campaign_repo = campaign_repo
        self.event_repo = event_repo

    async def execute(
        self,
        entity: UpdateCampaignInput,
    ) -> tuple[CampaignModel, bool]:

        try:
            existing = await self.campaign_repo.get_by_id(entity.id)

            campaign_model: CampaignModel = CampaignModel.model_validate(entity, from_attributes=True)
            updated = await self.campaign_repo.update(campaign_model)

            # A field change only re-runs the enhancer and the campaign
            # point: the files keep their processed state and their chunks,
            # so nothing is wiped here beyond the feed of the old run.
            changed = _fields_changed(existing, updated)
            if changed:
                await self.event_repo.delete_by_campaign(
                    EventFilterCriteria(campaign_id=entity.id)
                )

            return updated, changed
        except AppBaseException:
            raise
        except:
            raise OperationFailureException(500, "Internal server error")
