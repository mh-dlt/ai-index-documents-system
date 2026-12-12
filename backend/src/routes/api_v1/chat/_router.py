from fastapi import APIRouter

from .conversations._router import (
    router as conversations_router,
)
from .messages._router import router as messages_router

router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)

router.include_router(conversations_router)
router.include_router(messages_router)
