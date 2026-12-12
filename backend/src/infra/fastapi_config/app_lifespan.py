from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.infra.context.context_manager import (
    AppContextManager,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await AppContextManager.lazy_init_context()
        yield
    finally:
        await AppContextManager.terminate_context()
