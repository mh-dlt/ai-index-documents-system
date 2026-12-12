from fastapi import APIRouter

from .file._router import router as file_router

router = APIRouter(
    prefix="/campaigns",
    tags=["Ads"]
)

router.include_router(file_router)