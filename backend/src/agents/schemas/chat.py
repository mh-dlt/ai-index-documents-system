from pydantic import BaseModel, Field


class ChatSchema(BaseModel):

    title: str = Field(
        default="",
        description=(
            "A very short title for the whole conversation, capturing "
            "the user's main request. Read on the first message, so "
            "always base it on the user's message."
        ),
    )
    answer: str = Field(
        description="The reply shown to the user.",
    )
    search_text: str = Field(
        default="",
        description=(
            "Short natural-language description of what the user "
            "is looking for, used to search the campaign vector "
            "database. Empty when there is no commercial intent."
        ),
    )
