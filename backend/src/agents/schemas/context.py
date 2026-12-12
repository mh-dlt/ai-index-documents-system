from pydantic import BaseModel, Field

from src.dto.schemas.chat.chat_model import MessageModel


class AgentContext(BaseModel):
    history: list[MessageModel] = Field(default_factory=list)
    message: str