from enum import Enum

from pydantic import BaseModel


class DocumentFormat(str, Enum):
    TEXT = "text"
    PDF = "pdf"
    WORD = "word"
    IMAGE = "image"


class ReadDocumentInput(BaseModel):
    path: str


class ReadPdfDocumentInput(BaseModel):
    path: str


class ReadWordDocumentInput(BaseModel):
    path: str


class ReadImageDocumentInput(BaseModel):
    path: str
