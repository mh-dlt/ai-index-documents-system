from abc import ABC, abstractmethod

from minio import Minio


class BaseStorageClient(ABC):

    @abstractmethod
    def get_dependency(self) -> Minio:
        raise NotImplementedError
