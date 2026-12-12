from pydantic import (
    BaseModel,
    Field,
    field_validator,
)


class CreateCampaignInput(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=2000)
    category: str = Field(default="general", min_length=1, max_length=64)
    keywords: list[str] = Field(default_factory=list, max_length=50)

    @field_validator("keywords")
    @classmethod
    def _clean_keywords(
        cls, value: list[str]
    ) -> list[str]:
        seen: list[str] = []
        for keyword in value:
            cleaned = keyword.strip().lower()
            if cleaned and cleaned not in seen:
                seen.append(cleaned[:64])
        return seen[:50]


class UpdateCampaignInput(BaseModel):
    id: str | None = None
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    category: str | None = Field(default=None, min_length=1, max_length=64)
    keywords: list[str] | None = Field(default=None, max_length=50)