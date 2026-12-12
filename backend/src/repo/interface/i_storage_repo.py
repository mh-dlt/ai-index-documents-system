import tempfile
from abc import ABC, abstractmethod

from urllib3 import BaseHTTPResponse, HTTPHeaderDict


class IStorageRepo(ABC):

    @abstractmethod
    async def setup_bucket(
        bucket_name: str,
    ) -> bool:

        raise NotImplementedError

    @abstractmethod
    async def path_objects(
        bucket_name: str,
        path: str | None = None,
    ) -> list[str]:

        raise NotImplementedError

    @abstractmethod
    async def upload_object(
        bucket_name: str,
        path: str,
        file: tempfile.SpooledTemporaryFile | str,
        file_size: int | None = None,
        content_type: str | None = None,
    ) -> bool:

        raise NotImplementedError

    @abstractmethod
    async def get_object_stat(
        bucket_name: str,
        path: str,
    ) -> HTTPHeaderDict | None:

        raise NotImplementedError

    @abstractmethod
    async def get_object(
        bucket_name: str,
        path: str,
    ) -> BaseHTTPResponse:

        raise NotImplementedError

    @abstractmethod
    async def get_presigned_object(
        self,
        bucket_name: str,
        path: str,
    ) -> BaseHTTPResponse:

        raise NotImplementedError

    @abstractmethod
    async def get_url(
        bucket_name: str,
        path: str,
    ) -> str:

        raise NotImplementedError

    @abstractmethod
    async def delete_object(
        bucket_name: str,
        path: str,
    ) -> bool:

        raise NotImplementedError

    @abstractmethod
    async def upload_objects(
        bucket_name: str,
        s3_path: str,
        path: str,
    ) -> bool:

        raise NotImplementedError

    @abstractmethod
    async def clean_dir(
        bucket_name: str,
        path: str | None = None,
    ) -> bool:

        raise NotImplementedError

    @abstractmethod
    async def delete_objects(
        bucket_name: str,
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
