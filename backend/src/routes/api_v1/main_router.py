from fastapi import APIRouter

from src.routes.api_v1.campaign._router import (
    router as campaign_router,
)
from src.routes.api_v1.chat._router import (
    router as chat_router,
)
from src.routes.api_v1.events._router import (
    router as events_router,
)

ROUTE_PREFIX_VERSION_API = "/api/v1"

main_router_v1 = APIRouter()

main_router_v1.include_router(chat_router, prefix=ROUTE_PREFIX_VERSION_API)
main_router_v1.include_router(campaign_router, prefix=ROUTE_PREFIX_VERSION_API)
main_router_v1.include_router(events_router, prefix=ROUTE_PREFIX_VERSION_API)
