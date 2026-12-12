from typing import Annotated

from fastapi import Depends
from redis import Redis

from src.infra.context.app_context import AppContext
from src.repo.redis.redis_repo import RedisCacheRepo


def cache_client_depend():
    client = AppContext.cache_client
    yield from client.get_dependency()


def cache_repo_depend(
    client: Annotated[Redis, Depends(cache_client_depend)],
) -> RedisCacheRepo:

    if isinstance(client, Redis):
        return RedisCacheRepo(client)
