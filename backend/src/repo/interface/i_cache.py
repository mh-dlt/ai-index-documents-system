from abc import ABC, abstractmethod


class ICacheRepo(ABC):

    @abstractmethod
    def save(
        self,
        cache_id: str,
        data: dict | str,
        ttl: int,
    ) -> dict:
        raise NotImplementedError

    @abstractmethod
    def incrby(
        self,
        cache_id: str,
        amount: int,
    ) -> dict | str | None:
        raise NotImplementedError

    @abstractmethod
    def decrby(
        self,
        cache_id: str,
        amount: int,
    ) -> dict | str | None:
        raise NotImplementedError

    @abstractmethod
    def get(
        self,
        cache_id: str,
    ) -> dict | str | None:
        raise NotImplementedError

    @abstractmethod
    def delete(
        self,
        cache_id: str,
    ) -> bool | None:
        raise NotImplementedError
