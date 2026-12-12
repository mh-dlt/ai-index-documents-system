"""Chat endpoint: separation of AI output and sponsored content."""


async def test_chat_returns_answer_and_sponsored_ads(
    client, catalogue
):
    response = await client.post(
        "/api/v1/chat",
        json={
            "message": (
                "I am planning a trip to Italy and need a "
                "good travel camera."
            )
        },
    )
    assert response.status_code == 200
    body = response.json()

    assert body["response"]["type"] == "chat"
    assert body["response"]["content"]
    assert body["metadata"]["ad_count"] == len(body["ads"])
    assert body["metadata"]["ad_decision"] == "retrieved"
    assert body["metadata"]["request_id"]
    assert body["metadata"]["conversation_id"]
    assert body["metadata"]["trace_id"]

    ids = [ad["id"] for ad in body["ads"]]
    assert catalogue["camera"].id in ids
    assert all(ad["sponsored"] is True for ad in body["ads"])

    for ad in body["ads"]:
        assert ad["title"] not in body["response"]["content"]


async def test_chat_persists_the_conversation(client, catalogue):
    first = (
        await client.post(
            "/api/v1/chat",
            json={
                "message": "I need a modern sofa for my living room"
            },
        )
    ).json()
    conversation_id = first["metadata"]["conversation_id"]

    second = (
        await client.post(
            "/api/v1/chat",
            json={
                "message": "Which fabric works best?",
                "conversation_id": conversation_id,
            },
        )
    ).json()
    assert second["metadata"]["conversation_id"] == conversation_id

    history = (
        await client.get(f"/api/v1/chat/{conversation_id}")
    ).json()
    assert len(history) == 4
    assert [message["role"] for message in history] == [
        "user",
        "assistant",
        "user",
        "assistant",
    ]


async def test_opt_out_returns_no_ads(client, catalogue):
    body = (
        await client.post(
            "/api/v1/chat",
            json={
                "message": (
                    "I am planning a trip to Italy and need a "
                    "good travel camera."
                ),
                "personalize_ads": False,
            },
        )
    ).json()

    assert body["ads"] == []
    assert body["metadata"]["ad_count"] == 0
    assert body["metadata"]["ad_decision"] == "skipped_opt_out"
    assert body["response"]["content"]


async def test_non_commercial_message_returns_no_ads(
    client, catalogue
):
    body = (
        await client.post(
            "/api/v1/chat",
            json={
                "message": (
                    "Explain how a hash table handles collisions."
                )
            },
        )
    ).json()
    assert body["ads"] == []
    assert body["metadata"]["ad_decision"] == "skipped_no_intent"


async def test_unknown_conversation_is_404(client):
    response = await client.post(
        "/api/v1/chat",
        json={
            "message": "hello",
            "conversation_id": "does-not-exist",
        },
    )
    assert response.status_code == 404


async def test_empty_message_is_rejected(client):
    response = await client.post(
        "/api/v1/chat", json={"message": ""}
    )
    assert response.status_code == 422


async def test_chat_detects_an_image_request(client, catalogue):
    body = (
        await client.post(
            "/api/v1/chat",
            json={
                "message": (
                    "Generate an image of a modern sofa in a "
                    "living room"
                )
            },
        )
    ).json()
    assert body["response"]["type"] == "image"
    assert body["response"]["image_url"]
    assert body["metadata"]["interaction_type"] == "image"