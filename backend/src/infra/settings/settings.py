import os

from pydantic import Field
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)
from shared.dto.enums import Environment
from shared.infra.schemas.broker.nats import NatsParams
from shared.infra.schemas.database.mongodb import (
    MongodbParams,
)
from shared.infra.schemas.database.qdrant import (
    QdrantParams,
)
from shared.infra.schemas.llm.llm_params import LLMParams

from shared.infra.schemas.storage.minio_client import (
    MinioParams,
)


class Settings(BaseSettings):
    ENVIRONMENT: Environment

    NATS: NatsParams

    MONGODB: MongodbParams
    QDRANT: QdrantParams = Field(default_factory=QdrantParams)

    MINIO: MinioParams = Field(default_factory=MinioParams)

    LLM: LLMParams | None = None

    model_config = SettingsConfigDict(
        case_sensitive=False,
        env_file=[
            f".env.{os.getenv('ENVIRONMENT', 'dev')}",
            f"../.env.{os.getenv('ENVIRONMENT', 'dev')}",
        ],
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
    )


settings: Settings = Settings()
