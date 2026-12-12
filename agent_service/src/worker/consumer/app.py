from src.infra.broker_config.app import app
from src.worker.consumer.nats.broker import client
from src.worker.consumer.nats.campaign import register  # noqa: F401

app.add_broker(client.broker)
