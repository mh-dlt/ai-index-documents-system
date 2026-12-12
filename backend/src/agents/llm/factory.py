from langchain_openai import ChatOpenAI

from src.infra.settings.settings import settings

from .provider import LLMProvider


def llm_configured() -> bool:
    if settings.LLM is not None and settings.LLM.is_configured():
        return True

    raise RuntimeError("LLM provider is not configured")


def create_llm(
    temperature: float | None = None,
) -> LLMProvider:
    
    llm_configured()
    
    params = settings.LLM

    model = ChatOpenAI(
        base_url=params.base_url,
        api_key=params.api_key,
        model=params.model,
        temperature=(
            params.temperature if temperature is None else temperature
        ),
        max_retries=params.max_retries,
        timeout=params.timeout_seconds,
    )
    return LLMProvider(model)
