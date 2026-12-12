import tempfile

from pydantic import BaseModel, ConfigDict


class CreateFileInput(BaseModel):
    campaign_id: str
    
    
class FileInput(BaseModel):
    file: tempfile.SpooledTemporaryFile
    filename: str
    size: int | None = None
    content_type: str | None = None
    
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
    )