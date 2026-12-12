from pydantic import BaseModel, Field
from shared.dto.enums import MessageRole


class UpdateConversationInput(BaseModel):
    id: str | None = None
    title: str | None = Field(default=None, min_length=1, max_length=100)

class MessageInput(BaseModel):
    conversation_id: str | None = None
    message_id: str | int | None = None
    user_prompt: str = Field(min_length=1, max_length=8000)
    role: MessageRole = MessageRole.USER