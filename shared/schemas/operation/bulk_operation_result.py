from pydantic import BaseModel

from .operation_result import OperationResult


class BulkOperationResult(BaseModel):
    status: bool
    request: str
    results: list[OperationResult]
