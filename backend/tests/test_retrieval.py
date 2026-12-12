"""Retrieval: relevance, eligibility and zero-ad behaviour."""

import time


from src.dto.enums import AdDecisionOutcome
from src.dto.schemas.ads.ad_campaign import CampaignModel
from src.infra.schemas.ads.ads_params import AdsParams
from src.repo.mongodb.ads.campaign_repo import (
    CampaignRepo,
)
from src.repo.mongodb.ads.event_repo import (
    EventRepo,
)


def build_service(**overrides) -> AdService:
    return AdService(
        CampaignRepo(),
        EventRepo(),
        AdsParams(**overrides),
    )


async def extract(message: str, interaction: str = "chat"):
    return await AdContextService(AdsParams()).extract(
        message, interaction
    )


async def test_relevant_campaign_is_retrieved(
    catalogue
):
    service = build_service()
    context = await extract(
        "I am planning a trip to Italy and need a good "
        "travel camera."
    )
    result = await service.find_ads(context, "chat", True)

    ids = [campaign.id for campaign in result.ads]
    assert catalogue["camera"].id in ids
    assert result.outcome is AdDecisionOutcome.RETRIEVED
    assert result.considered >= 4


async def test_irrelevant_message_returns_no_ads(
    catalogue
):
    service = build_service()
    context = await extract(
        "How do I reverse a linked list in Python?"
    )
    result = await service.find_ads(context, "chat", True)

    assert result.ads == []
    assert result.outcome is AdDecisionOutcome.SKIPPED_NO_INTENT


async def test_paused_expired_and_future_campaigns_are_excluded(
    catalogue
):
    service = build_service()
    context = await extract(
        "I need a travel camera with a good lens"
    )
    result = await service.find_ads(context, "chat", True)
    ids = {campaign.id for campaign in result.ads}

    assert catalogue["paused"].id not in ids
    assert catalogue["expired"].id not in ids
    assert catalogue["future"].id not in ids


async def test_empty_catalogue_returns_zero_ads(mongo_client):
    service = build_service()
    context = await extract(
        "I am looking for a modern sofa for my living room"
    )
    result = await service.find_ads(context, "chat", True)

    assert result.ads == []
    assert result.outcome is AdDecisionOutcome.NO_CAMPAIGNS


async def test_targeting_metadata_can_exclude_a_campaign(
    catalogue
):
    repository = CampaignRepo()
    sofa = await repository.get_by_id(catalogue["sofa"].id)
    assert sofa is not None
    sofa.targeting_metadata = {
        "excluded_categories": ["home"]
    }
    await repository.update(sofa)

    service = build_service()
    context = await extract(
        "Generate an image of a modern minimalist living room"
    )
    result = await service.find_ads(context, "image", True)

    assert catalogue["sofa"].id not in {
        campaign.id for campaign in result.ads
    }


async def test_below_threshold_campaign_is_rejected(
    catalogue
):
    service = build_service( min_similarity=0.95)
    context = await extract(
        "I am planning a trip to Italy and need a good "
        "travel camera."
    )
    result = await service.find_ads(context, "chat", True)

    assert result.ads == []


async def test_retrieval_latency_is_reasonable(
    catalogue
):
    service = build_service()
    context = await extract("travel camera for italy")
    started = time.perf_counter()
    await service.find_ads(context, "chat", True)
    elapsed = time.perf_counter() - started

    assert elapsed < 2.0


async def test_campaign_model_is_used_by_services(
    catalogue
):
    repository = CampaignRepo()
    campaign = await repository.get_by_id(
        catalogue["camera"].id
    )
    assert isinstance(campaign, CampaignModel)
    assert campaign.campaign_status == "active"
