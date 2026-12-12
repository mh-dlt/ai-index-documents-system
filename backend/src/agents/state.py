from typing import TypedDict

from pydantic import Field


class AgentState(TypedDict, total=False):
    new_conversation: bool
    conversation_id: str
    title: str
    message_id: str
    user_prompt: str
    answer: str
    ads: list[str] = Field(default_factory=list)
