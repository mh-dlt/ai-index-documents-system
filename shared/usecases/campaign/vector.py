from shared.dto.schemas.campaign.campaign import CampaignModel
from shared.infra.embeddings.factory import (
    create_embedding_provider,
)
from shared.infra.embeddings.provider import EmbeddingProvider
from shared.repo.interface.campaign.i_vector_repo import (
    IVectorRepo,
)


class VectorService:

    def __init__(
        self,
        vector_repo: IVectorRepo | None = None,
        provider: EmbeddingProvider | None = None,
    ):

        self.vector_repo = vector_repo
        self.provider = provider or create_embedding_provider()

    async def index(
        self,
        campaign: CampaignModel,
        search_text: str,
        point_id: str | None = None,
        file_id: str | None = None,
        file_name: str | None = None,
    ) -> None:

        embeddings = self.provider.embed_documents(
            [search_text]
        )

        metadata = {
            "campaign_id": str(campaign.id),
            "title": campaign.title,
            "description": campaign.description,
            "category": campaign.category,
            "keywords": campaign.keywords,
            "enhanced_keywords": campaign.enhanced_keywords,
        }

        # Only chunk points belong to a file; the campaign point has none.
        if file_id:
            metadata["file_id"] = str(file_id)

        if file_name:
            metadata["file_name"] = file_name

        await self.vector_repo.upsert(
            point_id or str(campaign.id),
            search_text,
            embeddings[0],
            metadata,
        )

    async def remove(self, campaign_id: str) -> None:
        await self.vector_repo.delete([campaign_id])

    async def remove_file(
        self,
        campaign_id: str,
        file_id: str,
    ) -> None:
        await self.vector_repo.delete_by_file(campaign_id, file_id)

    async def search(
        self,
        query_text: str,
        limit: int,
    ) -> list[tuple[str, float]]:

        embeddings = self.provider.embed_documents([query_text])
        return await self.vector_repo.query(embeddings[0], limit)
