from pydantic import BaseModel, Field


class LLMParams(BaseModel):
    base_url: str = Field(default="")
    api_key: str = Field(default="")
    model: str = Field(default="")
    temperature: float = Field(default=0.2)
    max_retries: int = Field(default=2, ge=0, le=10)
    timeout_seconds: float = Field(default=60.0, gt=0)
    max_history_messages: int = Field(default=20, ge=0, le=100)

    def is_configured(self) -> bool:
        return bool(
            self.base_url and self.api_key and self.model
        )
