import base64
import html
import io
import re
from pathlib import Path

import docx
import pymupdf
from langchain_core.tools import StructuredTool

from src.agents.llm.provider import LLMProvider
from src.agents.prompts.documents import (
    DOCUMENT_VISION_PROMPT,
)
from src.agents.schemas.documents import (
    VisionTextSchema,
)
from src.agents.schemas.tools import (
    ReadDocumentInput,
    ReadImageDocumentInput,
    ReadPdfDocumentInput,
    ReadWordDocumentInput,
)
from src.agents.workspace.manager import WorkspaceManager

TEXT_FORMATS = {
    "txt", "md", "csv", "json", "xml",
    "yaml", "yml", "rst", "log", "html", "htm",
}
IMAGE_FORMATS = {
    "png", "jpg", "jpeg", "webp", "gif", "bmp",
}

IMAGE_MIME = {
    "png": "image/png",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "webp": "image/webp",
    "gif": "image/gif",
    "bmp": "image/bmp",
}

CHUNK_SIZE = 4000


def strip_html_tags(
    text: str,
) -> str:

    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    return html.unescape(text)


def chunk_text(
    text: str,
    chunk_size: int = CHUNK_SIZE,
) -> list[str]:

    text = text.strip()

    if not text:
        return []

    if len(text) <= chunk_size:
        return [text]

    return [
        text[i:i + chunk_size]
        for i in range(0, len(text), chunk_size)
    ]


async def describe_image(
    vision: LLMProvider,
    image: bytes,
    mime: str,
) -> str:

    encoded = base64.b64encode(image).decode()

    model = vision.structured(VisionTextSchema)

    messages = [
        {
            "role": "system",
            "content": DOCUMENT_VISION_PROMPT,
        },
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": "Extract the full text content of this document image.",
                },
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:{mime};base64,{encoded}"},
                },
            ],
        },
    ]

    response = await model.ainvoke(messages)

    return response.text


def create_document_tools(
    campaign_id: str,
    workspace: WorkspaceManager,
    vision: LLMProvider,
) -> list[StructuredTool]:

    async def read_document(
        path: str,
    ) -> str:

        content = await workspace.read_file(
            campaign_id,
            path,
        )

        text = content.decode("utf-8", errors="ignore")

        if Path(path).suffix.lower().lstrip(".") in {"html", "htm"}:
            text = strip_html_tags(text)

        return text

    async def read_pdf_document(
        path: str,
    ) -> str:

        content = await workspace.read_file(
            campaign_id,
            path,
        )

        document = pymupdf.open(stream=content, filetype="pdf")

        texts = []
        for page in document:
            image = page.get_pixmap(dpi=150).tobytes("png")
            texts.append(
                await describe_image(vision, image, "image/png")
            )

        return "\n\n".join(texts)

    async def read_word_document(
        path: str,
    ) -> str:

        content = await workspace.read_file(
            campaign_id,
            path,
        )

        document = docx.Document(io.BytesIO(content))

        texts = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        for rel in document.part.rels.values():
            if "image" in rel.reltype:
                suffix = Path(rel.target_part.partname).suffix.lower().lstrip(".")
                mime = IMAGE_MIME.get(suffix)
                if mime:
                    texts.append(
                        await describe_image(vision, rel.target_part.blob, mime)
                    )

        return "\n".join(texts)

    async def read_image_document(
        path: str,
    ) -> str:

        content = await workspace.read_file(
            campaign_id,
            path,
        )

        mime = IMAGE_MIME.get(
            Path(path).suffix.lower().lstrip("."),
            "image/png",
        )

        return await describe_image(vision, content, mime)

    return [
        StructuredTool.from_function(
            coroutine=read_document,
            name="read_document",
            description=(
                "Read a text document (txt, md, csv, json, "
                "xml, yaml, html) from the campaign workspace "
                "and return its full text."
            ),
            args_schema=ReadDocumentInput,
        ),
        StructuredTool.from_function(
            coroutine=read_pdf_document,
            name="read_pdf_document",
            description=(
                "Read a pdf document from the campaign "
                "workspace: each page is rendered as an image, "
                "read by a vision model and returned as text."
            ),
            args_schema=ReadPdfDocumentInput,
        ),
        StructuredTool.from_function(
            coroutine=read_word_document,
            name="read_word_document",
            description=(
                "Read a word document (docx) from the campaign "
                "workspace: paragraphs are extracted and "
                "embedded images are read by a vision model."
            ),
            args_schema=ReadWordDocumentInput,
        ),
        StructuredTool.from_function(
            coroutine=read_image_document,
            name="read_image_document",
            description=(
                "Read an image document (png, jpg, webp, gif, "
                "bmp) from the campaign workspace with a "
                "vision model and return its text."
            ),
            args_schema=ReadImageDocumentInput,
        ),
    ]
