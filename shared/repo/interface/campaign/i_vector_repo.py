from abc import ABC, abstractmethod


class IVectorRepo(ABC):

    @abstractmethod
    async def upsert(
        campaign_id: str,
        text: str,
        embedding: list[float],
        metadata: dict,
    ) -> None:

        raise NotImplementedError

    @abstractmethod
    async def delete(
        campaign_ids: list[str],
    ) -> None:

        raise NotImplementedError

    @abstractmethod
    async def delete_by_file(
        campaign_id: str,
        file_id: str,
    ) -> None:

        raise NotImplementedError
    
    @abstractmethod
    async def delete_all() -> None:

        raise NotImplementedError

    @abstractmethod
    async def query(
        embedding: list[float],
        limit: int,
    ) -> list[tuple[str, float]]:

        raise NotImplementedError
