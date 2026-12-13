import json
import os
import tempfile
from datetime import timedelta

import minio.error
from aiobotocore.session import get_session
from minio import Minio
from minio.deleteobjects import DeleteObject
from urllib3 import BaseHTTPResponse, HTTPHeaderDict

from shared.infra.schemas.storage.minio_client import MinioParams
from shared.repo.interface.storage.i_storage_repo import IStorageRepo


class MinioRepo(IStorageRepo):

    def __init__(
        self,
        params: MinioParams,
        client: Minio,
    ):

        self.params = params
        self.client = client

    async def setup_bucket(
        self,
    ) -> bool:

        if not self.client.bucket_exists(self.params.bucket):
            self.client.make_bucket(self.params.bucket)
            self.client.set_bucket_policy(
                self.params.bucket,
                json.dumps(
                    {
                        "Version": "2012-10-17",
                        "Statement": [
                            {
                                "Effect": "Allow",
                                "Principal": {"AWS": ["*"]},
                                "Action": ["s3:GetBucketLocation", "s3:ListBucket"],
                                "Resource": [f"arn:aws:s3:::{self.params.bucket}"]
                            },
                            {
                                "Effect": "Allow",
                                "Principal": {"AWS": ["*"]},
                                "Action": ["s3:GetObject"],
                                "Resource": [f"arn:aws:s3:::{self.params.bucket}/*"]
                            }
                        ]
                    }
                ),
            )

    async def path_objects(
        self,
        path: str | None = None,
    ) -> list[str | None]:

        try:
            await self.setup_bucket()
            objects = self.client.list_objects(
                bucket_name=self.params.bucket,
                prefix=path,
                recursive=True,
            )
            return [ i.object_name for i in objects]
        except minio.error.S3Error as e:
            print(e)
            return []

    async def upload_object(
        self,
        path: str,
        file: tempfile.SpooledTemporaryFile | str,
        file_size: int | None = None,
        content_type: str | None = None,
    ) -> bool:

        try:
            await self.setup_bucket()
            if isinstance(file, tempfile.SpooledTemporaryFile):
                if file_size and content_type:
                    self.client.put_object(self.params.bucket, path, file, file_size, content_type)
                else:
                    return False
            elif isinstance(file, str):
                self.client.fput_object(self.params.bucket, path, file)

            return True
        except minio.error.S3Error as e:
            print(f"Error: {e}")
            return False

    async def get_object_stat(
        self,
        path: str,
    ) -> HTTPHeaderDict | None:

        try:
            await self.setup_bucket()
            return self.client.stat_object(self.params.bucket, path).metadata
        except minio.error.S3Error as e:
            print(f"Error: {e}")
            return None

    async def get_object(
        self,
        path: str,
    ) -> BaseHTTPResponse:

        try:
            await self.setup_bucket()
            return self.client.get_object(self.params.bucket, path)
        except minio.error.S3Error as e:
            print(f"Error: {e}")
            return False

    async def get_presigned_object(
        self,
        path: str,
    ) -> BaseHTTPResponse:

        try:
            await self.setup_bucket()
            return self.client.presigned_get_object(self.params.bucket, path, timedelta(hours=1))
        except minio.error.S3Error as e:
            print(f"Error: {e}")
            return False

    async def get_url(
        self,
        path: str,
    ) -> str:

        try:
            await self.setup_bucket()
            return self.client.get_presigned_url("GET", self.params.bucket, path)
        except minio.error.S3Error as e:
            print(f"Error: {e}")
            return False

    async def delete_object(
        self,
        path: str,
    ) -> bool:

        try:
            await self.setup_bucket()
            self.client.remove_object(self.params.bucket, path)
            return True
        except minio.error.S3Error as e:
            print(f"Error: {e}")
            return False

    async def upload_objects(
        self,
        s3_path: str,
        path: str,
    ) -> bool:

        try:
            for root, dirs, files in os.walk(path):
                for file in files:
                    local_file = os.path.join(root, file)
                    object_name = os.path.relpath(local_file, path)
                    await self.upload_object(
                        self.params.bucket,
                        s3_path + "/" + object_name,
                        local_file,
                    )

            return True
        except minio.error.S3Error as e:
            print(f"Error: {e}")
            return False

    async def clean_dir(
        self,
        path: str | None = None,
    ) -> bool:

        try:
            await self.setup_bucket()
            objects_list = await self.path_objects(path)
            delete_list = [ DeleteObject(name=i) for i in objects_list ]
            if delete_list:
                errors = self.client.remove_objects(self.params.bucket, delete_list)
                for err in errors:
                    print(err)

            return True
        except minio.error.S3Error as e:
            print(f"Error: {e}")
            return False

    async def delete_objects(
        self,
        path: str,
    ) -> bool:

        try:
            clean = await self.clean_dir(path)
            if clean:
                clean = await self.delete_object(path)

            return clean
        except minio.error.S3Error as e:
            print(f"Error: {e}")
            return False

    async def stream_file(
        self,
        path: str,
        chunk_size=1024 * 1024,
    ):

        session = get_session()
        async with session.create_client(
            "s3",
            endpoint_url=f"http://{self.params.host}",
            aws_access_key_id=self.params.access_key,
            aws_secret_access_key=self.params.secret_key,
            # region_name="us-east-1",
        ) as s3:

            response = await s3.get_object(
                Bucket=self.params.bucket,
                Key=path,
            )

            body = response["Body"]

            while True:
                chunk = await body.read(chunk_size)

                if not chunk:
                    break

                yield chunk
