from beanie import Document, PydanticObjectId, before_event, Update
from datetime import datetime, timezone

from shared.dto.schemas.campaign.file import FileModel


class FileCollection(FileModel, Document):

    id: PydanticObjectId = None
    campaign_id: PydanticObjectId
    name: str
    is_proccessed: bool = False

    class Settings:
        name = "file"

    @before_event(Update)
    def set_updated_at(self):
        self.updated_at = datetime.now(timezone.utc)