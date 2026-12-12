"""Test configuration: a local MongoDB, no other external services.

Environment variables are set before any ``src`` import so ``Settings``
never depends on Docker service names. Tests run against the
``platform_test`` database on localhost:27018 (start it with
``docker compose up -d mongodb-service``).

All database-touching fixtures are async: pymongo's AsyncMongoClient
binds to one event loop, so the app is exercised through
``httpx.ASGITransport`` on the same loop as the repositories.
"""

import os
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
REPO_DIR = BACKEND_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))
sys.path.insert(0, str(REPO_DIR))

os.environ["ENVIRONMENT"] = "test"
os.environ["NATS__URL"] = "nats://localhost:4222"
os.environ["MONGODB__HOST"] = "localhost"
os.environ["MONGODB__PORT"] = "27018"
os.environ["MONGODB__USERNAME"] = "admin"
os.environ["MONGODB__PASSWORD"] = "adminpassword"
os.environ["MONGODB__DB_NAME"] = "platform_test"
os.environ["LLM__BASE_URL"] = ""
os.environ["LLM__API_KEY"] = ""
os.environ["LLM__MODEL"] = ""
os.environ["IMAGE__BASE_URL"] = ""
os.environ["IMAGE__API_KEY"] = ""
os.environ["IMAGE__MODEL"] = ""
os.environ["IMAGE__STORAGE_DIR"] = str(
    REPO_DIR / "data" / "test-generated"
)

from datetime import UTC, datetime

import pytest
from httpx import ASGITransport, AsyncClient

from src.dto.enums import CampaignStatus
from src.dto.schemas.ads.ad_campaign import CampaignModel
from src.infra.database.mongodb.collections.ads.ad_campaign import (
    CampaignCollection,
)
from src.infra.database.mongodb.collections.ads.ad_click import (
    AdClickCollection,
)
from src.infra.database.mongodb.collections.ads.ad_impression import (
    AdImpressionCollection,
)
from backend.src.infra.database.mongodb.collections.chat.conversation import (
    ConversationCollection,
)
from backend.src.infra.database.mongodb.collections.chat.message import (
    MessageCollection,
)
from src.infra.database.mongodb.connection import (
    init_mongodb_client,
)
from src.infra.settings.settings import settings
from src.repo.mongodb.ads.campaign_repo import (
    CampaignRepo,
)
from src.routes.depends.mongo_db_depend import (
    mongo_db_client_depend,
)

_COLLECTIONS = [
    CampaignCollection,
    AdImpressionCollection,
    AdClickCollection,
    ConversationCollection,
    MessageCollection,
]


@pytest.fixture()
async def mongo_client():
    client = await init_mongodb_client(
        host=settings.MONGODB.host,
        port=settings.MONGODB.port,
        username=settings.MONGODB.username,
        password=settings.MONGODB.password,
        db_name=settings.MONGODB.db_name,
    )
    for collection in _COLLECTIONS:
        await collection.find_all().delete()
    try:
        yield client
    finally:
        await client.close()


@pytest.fixture()
async def client(mongo_client):
    from src.main import app

    app.dependency_overrides[mongo_db_client_depend] = (
        lambda: mongo_client
    )
    transport = ASGITransport(app=app)
    async with AsyncClient(
        transport=transport, base_url="http://test"
    ) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture(autouse=True)
def _reset_rate_limiters():
    from src.routes.api_v1.campaign import ads as ads_module

    ads_module._impression_limiter.reset()
    ads_module._click_limiter.reset()
    yield


@pytest.fixture(autouse=True)
def _image_storage(tmp_path, monkeypatch):
    directory = tmp_path / "generated"
    directory.mkdir()
    monkeypatch.setattr(
        settings.IMAGE, "storage_dir", str(directory)
    )
    monkeypatch.setattr(
        settings.IMAGE, "public_prefix", "/media/generated"
    )
    yield directory


async def make_campaign(
    title: str,
    description: str = "",
    category: str = "general",
    keywords: list[str] | None = None,
    status: CampaignStatus = CampaignStatus.ACTIVE,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    image_url: str | None = None,
    target_url: str | None = None,
    advertiser_id: str = "adv-1",
    created_at: datetime | None = None,
    budget: float | None = 1000.0,
    spent: float = 0.0,
    targeting_metadata: dict | None = None,
) -> CampaignModel:

    keywords = keywords or []
    campaign = CampaignModel(
        advertiser_id=advertiser_id,
        title=title,
        description=description,
        target_url=target_url
        or f"https://example.com/{abs(hash(title))}",
        image_url=image_url,
        category=category,
        keywords=keywords,
        campaign_status=status.value,
        start_date=start_date,
        end_date=end_date,
        budget=budget,
        spent=spent,
        targeting_metadata=targeting_metadata or {},
        created_at=created_at or datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )
    created = await CampaignRepo().create(campaign)
    return created


@pytest.fixture()
async def catalogue(mongo_client):
    """A small, realistic campaign catalogue keyed by role."""

    return {
        "camera": await make_campaign(
            "Voyager Travel Camera",
            "Compact mirrorless travel camera with weather sealing.",
            category="photography",
            keywords=[
                "travel camera",
                "mirrorless",
                "photography",
                "lens",
            ],
        ),
        "sofa": await make_campaign(
            "Halden Modular Sofa",
            "Low-profile modular sofa for minimalist living rooms.",
            category="home",
            keywords=[
                "modern sofa",
                "living room",
                "furniture",
                "minimalist",
            ],
        ),
        "light": await make_campaign(
            "Arc Pendant Light",
            "Warm dimmable pendant lighting for living rooms.",
            category="home",
            keywords=[
                "interior lighting",
                "pendant lamp",
                "living room lighting",
            ],
        ),
        "watch": await make_campaign(
            "Pulse Run GPS Watch",
            "GPS running watch with heart-rate tracking.",
            category="fitness",
            keywords=[
                "running watch",
                "gps watch",
                "training",
            ],
        ),
        "paused": await make_campaign(
            "Paused Camera Deal",
            "Travel camera campaign that is currently paused.",
            category="photography",
            keywords=["travel camera", "mirrorless"],
            status=CampaignStatus.PAUSED,
        ),
        "expired": await make_campaign(
            "Expired Italy Tour",
            "Italy travel tour that already ended.",
            category="travel",
            keywords=["italy travel", "tour"],
            end_date=datetime(2020, 1, 1, tzinfo=UTC),
        ),
        "future": await make_campaign(
            "Future Camera Launch",
            "Travel camera campaign starting next year.",
            category="photography",
            keywords=["travel camera", "launch"],
            start_date=datetime(2099, 1, 1, tzinfo=UTC),
        ),
    }
