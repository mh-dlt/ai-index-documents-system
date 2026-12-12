from pydantic import BaseModel


class UpdateFileInput(BaseModel):
    id: str