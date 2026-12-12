from abc import ABC, abstractmethod

from pymongo.asynchronous.mongo_client import (
    AsyncMongoClient,
)
from qdrant_client import QdrantClient


class BaseDatabaseClient(ABC):
    @abstractmethod
    def get_dependency(self) -> AsyncMongoClient:
        raise NotImplementedError


class VectorDatabaseClient(ABC):
    @abstractmethod
    def get_dependency(self) -> QdrantClient:
        raise NotImplementedError
