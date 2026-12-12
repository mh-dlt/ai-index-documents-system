import posixpath

from urllib3 import BaseHTTPResponse

from src.agents.workspace.exceptions import (
    FileTooLargeError,
    UnsafePathError,
)
from src.agents.workspace.safety import ensure_inside
from src.repo.interface.i_storage_repo import IStorageRepo


class WorkspaceManager:

    def __init__(
        self,
        storage_repo: IStorageRepo,
        bucket_name: str,
        max_file_size: int = 5 * 1024 * 1024,
    ):
        self.storage_repo = storage_repo
        self.bucket_name = bucket_name
        self.max_file_size = max_file_size

    def project_root(
        self,
        campaign_id: str,
    ) -> str:

        return ensure_inside(
            campaign_id,
            campaign_id,
        )

    def resolve_path(
        self,
        campaign_id: str,
        relative_path: str,
    ) -> str:

        root = self.project_root(
            campaign_id
        )

        if not relative_path:
            raise UnsafePathError(
                "Path cannot be empty"
            )

        if posixpath.isabs(relative_path):
            raise UnsafePathError(
                "Absolute paths are not allowed"
            )

        return ensure_inside(
            root + "/" + relative_path,
            root,
        )

    async def list_files(
        self,
        campaign_id: str,
    ) -> list[str]:

        root = self.project_root(
            campaign_id
        )

        objects = await self.storage_repo.path_objects(
            self.bucket_name,
            root,
        )

        return [
            object_name[len(root) + 1:]
            for object_name in objects
            if object_name and object_name != root
        ]

    async def read_file(
        self,
        campaign_id: str,
        relative_path: str,
    ) -> bytes:

        path = self.resolve_path(
            campaign_id,
            relative_path,
        )

        response: BaseHTTPResponse = await self.storage_repo.get_object(
            self.bucket_name,
            path,
        )

        if not response:
            raise FileNotFoundError(
                f"file not found: {relative_path}",
            )

        content = response.read()
        response.close()
        response.release_conn()

        if len(content) > self.max_file_size:
            raise FileTooLargeError(
                f"File is too large: {relative_path}"
            )

        return content
