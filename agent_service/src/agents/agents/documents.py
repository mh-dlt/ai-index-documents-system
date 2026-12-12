from pathlib import Path

from langchain_core.tools import BaseTool

from shared.infra.exceptions.exceptions import (
    OperationFailureException,
)
from src.agents.llm.provider import LLMProvider
from src.agents.schemas.documents import (
    DocumentContentSchema,
)
from src.agents.tools.documents import (
    IMAGE_FORMATS,
    TEXT_FORMATS,
)
from src.agents.tools.registry import ToolRegistry


class DocumentsAgent:

    name = "documents"

    def __init__(
        self,
        llm: LLMProvider,
    ):

        self.llm = llm

    async def run(
        self,
        file_name: str,
        tools: list[BaseTool],
    ) -> DocumentContentSchema:

        registry = ToolRegistry(tools)

        suffix = Path(file_name).suffix.lower().lstrip(".")

        if suffix in TEXT_FORMATS:
            tool = registry.get("read_document")
        elif suffix == "pdf":
            tool = registry.get("read_pdf_document")
        elif suffix in {"docx", "doc"}:
            tool = registry.get("read_word_document")
        elif suffix in IMAGE_FORMATS:
            tool = registry.get("read_image_document")
        else:
            raise OperationFailureException(
                400,
                f"Unsupported document format: {suffix}",
            )

        text = await tool.ainvoke({"path": file_name})

        return DocumentContentSchema(text=text)
