from minio import Minio
from pydantic import BaseModel, ConfigDict

from .storage_client import BaseStorageClient
from .storage_params import BaseStorageParams


class MinioParams(BaseStorageParams):
    bucket: str = "campaigns"

class MinioClient(BaseStorageClient, BaseModel):
    params: MinioParams
    client: Minio

    model_config = ConfigDict(
        arbitrary_types_allowed=True,
    )

    def get_dependency(self):
        yield self.client
