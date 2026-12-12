from shared.repo.interface.campaign.i_vector_repo import (
    IVectorRepo,
)
from shared.repo.qdrant.vector_repo import VectorRepo

from src.infra.context.app_context import AppContext


def vector_repo_depend() -> IVectorRepo:

    return VectorRepo(
        AppContext.vector_client.client,
        AppContext.vector_client.params.collection,
        AppContext.vector_client.params.min_score,
    )
