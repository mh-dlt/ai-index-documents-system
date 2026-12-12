"""Image generation endpoint and its contextual advertising."""


async def test_generate_image_returns_image_and_ads(
    client, catalogue, _image_storage
):
    response = await client.post(
        "/api/v1/images/generate",
        json={
            "prompt": (
                "Generate an image of a modern minimalist "
                "living room with a sofa and warm lighting."
            )
        },
    )
    assert response.status_code == 200
    body = response.json()

    assert body["response"]["type"] == "image"
    assert body["response"]["image_url"].startswith(
        "/media/generated/"
    )
    assert body["response"]["image_url"].endswith(".svg")
    assert body["metadata"]["model"] == "local-renderer"

    filename = body["response"]["image_url"].rsplit("/", 1)[-1]
    assert (_image_storage / filename).exists()

    ids = [ad["id"] for ad in body["ads"]]
    assert catalogue["sofa"].id in ids
    assert all(ad["sponsored"] is True for ad in body["ads"])


async def test_image_prompt_is_preserved(client, catalogue):
    prompt = "Generate an image of a calm reading corner"
    body = (
        await client.post(
            "/api/v1/images/generate",
            json={"prompt": prompt},
        )
    ).json()
    assert body["response"]["content"] == prompt


async def test_image_without_commercial_context_has_no_ads(
    client, catalogue
):
    body = (
        await client.post(
            "/api/v1/images/generate",
            json={"prompt": "Generate an image of a sine wave"},
        )
    ).json()
    assert body["response"]["image_url"]
    assert body["ads"] == []
    assert body["metadata"]["ad_count"] == 0


async def test_empty_prompt_is_rejected(client):
    response = await client.post(
        "/api/v1/images/generate", json={"prompt": ""}
    )
    assert response.status_code == 422


async def test_prompt_without_an_image_verb_still_generates(
    client, catalogue
):
    response = await client.post(
        "/api/v1/images/generate",
        json={
            "prompt": "A warm minimalist living room with a linen sofa"
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["response"]["type"] == "image"
    assert body["response"]["image_url"]