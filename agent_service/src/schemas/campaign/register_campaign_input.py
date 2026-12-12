from pydantic import BaseModel

from shared.dto.enums import CampaignPipeline


class RegisterCampaignInput(BaseModel):
    campaign_id: str
    # Messages published before the pipelines existed carry no scope, and
    # they mean a full run.
    pipeline: CampaignPipeline = CampaignPipeline.FULL
