from pydantic import BaseModel, Field


class VisionTextSchema(BaseModel):

    text: str = Field(
        description=(
            "Full plain text extracted from the document "
            "image, preserving reading order."
        ),
    )


class DocumentContentSchema(BaseModel):

    text: str = Field(
        default="",
        description=(
            "Full plain text extracted from the document."
        ),
    )


class DocumentVectorSchema(BaseModel):

    search_text: str = Field(
        description=(
            "Self-contained natural-language description of "
            "what this document chunk contains: topics, "
            "entities and facts, preserving the chunk's key "
            "terms. No personal data."
        ),
    )
    keywords: list[str] = Field(
        default_factory=list,
        description=(
            "Topic keywords extracted from the chunk itself, "
            "lowercase, 1-4 words each, no duplicates, at "
            "most 15 entries."
        ),
    )
    categories: list[str] = Field(
        default_factory=list,
        description=(
            "Topical categories derived from the chunk "
            "content, e.g. manuals, invoices, reports. At "
            "most 3."
        ),
    )
