"""Campaign management: validation and persistence."""

from src.repo.mongodb.ads.campaign_repo import (
    CampaignRepo,
)

CAMPAIGN = {
    "advertiser_id": "adv-test",
    "title": "Trailhead Hiking Backpack",
    "description": (
        "40L hiking backpack for multi-day mountain trips."
    ),
    "target_url": "https://example.com/trailhead",
    "category": "travel",
    "keywords": ["hiking backpack", "outdoor", "travel gear"],
}


async def test_create_campaign_persists(client):
    response = await client.post(
        "/api/v1/ads/campaigns", json=CAMPAIGN
    )
    assert response.status_code == 201
    body = response.json()
    assert body["title"] == CAMPAIGN["title"]
    assert body["campaign_status"] == "active"

    campaign = await CampaignRepo().get_by_id(
        body["id"]
    )
    assert campaign.advertiser_id == body["advertiser_id"]


async def test_invalid_target_urls_are_rejected(client):
    for url in (
        "javascript:alert(1)",
        "http://localhost:8000/admin",
        "ftp://example.com/file",
        "https://user:pass@example.com/x",
    ):
        response = await client.post(
            "/api/v1/ads/campaigns",
            json={**CAMPAIGN, "target_url": url},
        )
        assert response.status_code == 400, url


async def test_update_campaign(client):
    created = (
        await client.post(
            "/api/v1/ads/campaigns", json=CAMPAIGN
        )
    ).json()

    response = await client.patch(
        f"/api/v1/ads/campaigns/{created['id']}",
        json={"title": "Trailhead Hiking Backpack II"},
    )
    assert response.status_code == 200
    assert (
        response.json()["title"]
        == "Trailhead Hiking Backpack II"
    )


async def test_delete_campaign(client):
    created = (
        await client.post(
            "/api/v1/ads/campaigns", json=CAMPAIGN
        )
    ).json()

    response = await client.delete(
        f"/api/v1/ads/campaigns/{created['id']}"
    )
    assert response.status_code == 204

    listing = (
        await client.get("/api/v1/ads/campaigns")
    ).json()
    assert listing == []


async def test_campaign_window_validation(client):
    response = await client.post(
        "/api/v1/ads/campaigns",
        json={
            **CAMPAIGN,
            "start_date": "2027-01-02T00:00:00Z",
            "end_date": "2027-01-01T00:00:00Z",
        },
    )
    assert response.status_code == 400
