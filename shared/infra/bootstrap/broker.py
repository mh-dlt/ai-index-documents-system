from faststream.nats import NatsBroker

from shared.infra.schemas.broker.nats import NatsClient, NatsParams


def init_nats(
    params: NatsParams,
) -> NatsClient:

    client = NatsBroker(
        servers=[params.url]
    )

    return NatsClient(
        params=params,
        broker=client
    )


def init_broker_client(
    params: NatsParams,
) -> NatsClient:

    return init_nats(params)


async def terminate_broker_client(
    context: NatsClient | None = None,
):

    if not context:
        return

    if isinstance(context, NatsClient):
        await context.broker.stop()
