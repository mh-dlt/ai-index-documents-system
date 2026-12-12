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
