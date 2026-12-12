import uuid

from qdrant_client import QdrantClient
from qdrant_client.models import (
    FieldCondition,
    Filter,
    FilterSelector,
    MatchValue,
    PointStruct,
)

from shared.repo.interface.campaign.i_vector_repo import (
    IVectorRepo,
)


def _to_uuid(campaign_id: str) -> uuid.UUID:
    return uuid.uuid5(uuid.NAMESPACE_URL, campaign_id)


class VectorRepo(IVectorRepo):

    def __init__(
        self,
        client: QdrantClient,
        collection: str,
        min_score: float | None = None,
    ):
        self.client = client
        self.collection = collection
        self.min_score = min_score

    async def upsert(
        self,
        campaign_id: str,
        text: str,
        embedding: list[float],
        metadata: dict,
    ) -> None:

        self.client.upsert(
            collection_name=self.collection,
            points=[
                PointStruct(
                    id=str(_to_uuid(campaign_id)),
                    vector=embedding,
                    payload=metadata,
                ),
            ],
        )

    async def delete(
        self,
        campaign_ids: list[str],
    ) -> None:

        # A campaign owns one base point plus one point per document
        # chunk, so the removal goes through the payload instead of ids.
        if campaign_ids:
            self.client.delete(
                collection_name=self.collection,
                points_selector=FilterSelector(
                    filter=Filter(
                        must=[
                            FieldCondition(
                                key="campaign_id",
                                match=MatchValue(value=str(campaign_id)),
                            )
                            for campaign_id in campaign_ids
                        ]
                    )
                ),
            )
            
    async def delete_by_file(
        self,
        campaign_id: str,
        file_id: str,
    ) -> None:

        # Chunk points carry their file, so one replaced document drops its
        # old chunks without touching the campaign point or the other files.
        self.client.delete(
            collection_name=self.collection,
            points_selector=FilterSelector(
                filter=Filter(
                    must=[
                        FieldCondition(
                            key="campaign_id",
                            match=MatchValue(value=str(campaign_id)),
                        ),
                        FieldCondition(
                            key="file_id",
                            match=MatchValue(value=str(file_id)),
                        ),
                    ]
                )
            ),
        )

    async def delete_all(
        self,
    ) -> None:

        self.client.delete(
            collection_name=self.collection,
            points_selector=FilterSelector(
                filter=Filter(
                    must=[]
                )
            ),
        )

    async def query(
        self,
        embedding: list[float],
        limit: int,
    ) -> list[tuple[str, float]]:

        if limit <= 0:
            return []

        # One campaign may own several chunk points; over-fetch so that
        # after dropping weak scores and duplicates `limit` campaigns remain.
        results = self.client.query_points(
            collection_name=self.collection,
            query=embedding,
            limit=limit * 3,
            with_payload=True,
        ).points

        best: dict[str, float] = {}
        for point in results:
            if not point.payload or "campaign_id" not in point.payload:
                continue

            if self.min_score is not None and point.score < self.min_score:
                continue

            campaign_id = point.payload["campaign_id"]
            if campaign_id not in best or point.score > best[campaign_id]:
                best[campaign_id] = point.score

        ranked = sorted(
            best.items(),
            key=lambda item: item[1],
            reverse=True,
        )

        return ranked[:limit]
