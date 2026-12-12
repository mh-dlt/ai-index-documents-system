from redis import Redis


def init_redis_client(
    host: str,
    port: int,
    password: str | None = None,
) -> Redis:

    return Redis(
        host=host,
        port=port,
        password=password,
        decode_responses=True,
    )
