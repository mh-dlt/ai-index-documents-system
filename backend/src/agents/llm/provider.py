from typing import TypeVar

from langchain_core.language_models import BaseChatModel
from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


class LLMProvider:

    def __init__(self, model: BaseChatModel):
        self.model = model

    def structured(self, schema: type[T]):
        return self.model.with_structured_output(schema)
