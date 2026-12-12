"""Public advertising endpoints."""


async def test_list_ads_for_a_query(client, catalogue):
    response = await client.get(
        "/api/v1/ads",
        params={
            "query": (
                "I need a modern sofa for a minimalist "
                "living room"
            )
        },
    )
    assert response.status_code == 200
    body = response.json()
    ids = [ad["id"] for ad in body["ads"]]
    assert catalogue["sofa"].id in ids
    assert body["metadata"]["ad_decision"] == "retrieved"

    for ad in body["ads"]:
        assert ad["sponsored"] is True
        assert "advertiser_id" not in ad
        assert "budget" not in ad


async def test_list_ads_without_match_returns_empty(
    client, catalogue
):
    body = (
        await client.get(
            "/api/v1/ads",
            params={"query": "how to sort a binary tree"},
        )
    ).json()
    assert body["ads"] == []
    assert body["metadata"]["ad_decision"] in {
        "no_campaigns",
        "skipped_no_intent",
    }


async def test_impressions_are_idempotent(client, catalogue):
    payload = {
        "ad_ids": [
            catalogue["sofa"].id,
            catalogue["light"].id,
        ],
        "request_id": "req-fixed",
    }
    first = (
        await client.post("/api/v1/ads/impressions", json=payload)
    ).json()
    second = (
        await client.post("/api/v1/ads/impressions", json=payload)
    ).json()

    assert first["recorded"] == 2
    assert second["recorded"] == 0


async def test_impressions_ignore_unknown_ad_ids(
    client, catalogue
):
    body = (
        await client.post(
            "/api/v1/ads/impressions",
            json={
                "ad_ids": [
                    "000000000000000000000000",
                    catalogue["sofa"].id,
                ],
                "request_id": "req-unknown",
            },
        )
    ).json()
    assert body["recorded"] == 1


async def test_click_returns_the_campaign_target(
    client, catalogue
):
    body = (
        await client.post(
            "/api/v1/ads/clicks",
            json={"ad_id": catalogue["camera"].id},
        )
    ).json()
    assert body["ad_id"] == catalogue["camera"].id
    assert body["target_url"].startswith("https://")


async def test_click_on_unknown_ad_is_404(client):
    response = await client.post(
        "/api/v1/ads/clicks",
        json={"ad_id": "000000000000000000000000"},
    )
    assert response.status_code == 404


async def test_click_endpoint_is_rate_limited(
    client, catalogue, monkeypatch
):
    from src.infra.settings.settings import settings

    monkeypatch.setattr(
        settings.ADS, "click_rate_limit_per_minute", 1
    )
    first = await client.post(
        "/api/v1/ads/clicks",
        json={"ad_id": catalogue["camera"].id},
    )
    second = await client.post(
        "/api/v1/ads/clicks",
        json={"ad_id": catalogue["camera"].id},
    )
    assert first.status_code == 200
    assert second.status_code == 429