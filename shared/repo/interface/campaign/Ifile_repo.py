from abc import ABC, abstractmethod

from shared.dto.schemas.campaign.file import FileModel
from shared.schemas.filter.file_filter_criteria import FileFilterCriteria


class IFileRepo(ABC):

    @abstractmethod
    async def create(
        file: FileModel,
    ) -> FileModel:

        raise NotImplementedError

    @abstractmethod
    async def get_by_id(
        file_id: str,
    ) -> FileModel:

        raise NotImplementedError

    @abstractmethod
    async def update(
        file: FileModel,
    ) -> FileModel:

        raise NotImplementedError

    @abstractmethod
    async def delete_by_id(
        file_id: str,
    ) -> bool:

        raise NotImplementedError

    @abstractmethod
    async def get_by_campaign_id(
        campaign_id: str,
        criteria: FileFilterCriteria | None = None,
    ) -> list[FileModel]:

        raise NotImplementedError

    @abstractmethod
    async def delete_by_campaign_id(
        campaign_id: str,
    ) -> bool:

        raise NotImplementedError

    @abstractmethod
    async def delete_all() -> bool:

        raise NotImplementedError