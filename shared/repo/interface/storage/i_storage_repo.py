import tempfile
from abc import ABC, abstractmethod

from urllib3 import BaseHTTPResponse, HTTPHeaderDict


class IStorageRepo(ABC):

    @abstractmethod
    async def setup_bucket() -> bool:

        raise NotImplementedError

    @abstractmethod
    async def path_objects(
        path: str | None = None,
    ) -> list[str]:

        raise NotImplementedError

    @abstractmethod
    async def upload_object(
        path: str,
        file: tempfile.SpooledTemporaryFile | str,
        file_size: int | None = None,
        content_type: str | None = None,
    ) -> bool:

        raise NotImplementedError

    @abstractmethod
    async def get_object_stat(
        path: str,
    ) -> HTTPHeaderDict | None:

        raise NotImplementedError

    @abstractmethod
    async def get_object(
        path: str,
    ) -> BaseHTTPResponse:

        raise NotImplementedError

    @abstractmethod
    async def get_presigned_object(
        self,
        path: str,
    ) -> BaseHTTPResponse:

        raise NotImplementedError

    @abstractmethod
    async def get_url(
        path: str,
    ) -> str:

        raise NotImplementedError

    @abstractmethod
    async def delete_object(
        path: str,
    ) -> bool:

        raise NotImplementedError

    @abstractmethod
    async def upload_objects(
        s3_path: str,
        path: str,
    ) -> bool:

        raise NotImplementedError

    @abstractmethod
    async def clean_dir(
        path: str | None = None,
    ) -> bool:

        raise NotImplementedError

    @abstractmethod
    async def delete_objects(
        path: str,
    ) -> bool:

        raise NotImplementedError

    @abstractmethod
    async def stream_file(
        bucket: str,
        path: str,
        chunk_size=1024 * 1024,
    ):

        raise NotImplementedError
