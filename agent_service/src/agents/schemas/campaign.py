from pydantic import BaseModel, Field


class KeywordEnhancementSchema(BaseModel):

    keywords: list[str] = Field(
        default_factory=list,
        description=(
            "Enhanced keyword list: the original intent plus "
            "synonyms, related product terms and buying phrases. "
            "Lowercase, short (1-4 words each), no duplicates, "
            "at most 25 entries."
        ),
    )


class VectorDataSchema(BaseModel):

    search_text: str = Field(
        description=(
            "Single search document for the vector database: "
            "the product offer, its use cases and the merged "
            "original + enhanced keywords, written as natural "
            "shopping language. No personal data."
        ),
    )
    keywords: list[str] = Field(
        default_factory=list,
        description=(
            "Final normalized keyword list (original + enhanced), "
            "lowercase, no duplicates, at most 25 entries."
        ),
    )
    categories: list[str] = Field(
        default_factory=list,
        description=(
            "Commercial categories this campaign belongs to, "
            "e.g. travel, photography, home. At most 3."
        ),
    )
