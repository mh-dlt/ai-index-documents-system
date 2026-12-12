from shared.dto.enums import CampaignPipeline
from shared.repo.interface.campaign.i_campaign_repo import (
    ICampaignRepo,
)
from shared.repo.interface.campaign.i_event_repo import (
    IEventRepo,
)
from shared.repo.interface.campaign.i_vector_repo import (
    IVectorRepo,
)
from shared.repo.interface.campaign.Ifile_repo import (
    IFileRepo,
)
from shared.usecases.campaign.vector import VectorService
from src.agents.graph.init_state import init_state
from src.agents.graph.workflow import build_graph
from src.agents.llm.factory import create_llm
from src.agents.workspace.manager import WorkspaceManager
from src.infra.settings.settings import settings
from src.repo.interface.i_storage_repo import IStorageRepo
from src.usecases.campaign.campaign import CampaignService
from src.usecases.event.event import EventService


class RunAgent:

    def __init__(
        self,
        campaign_repo: ICampaignRepo,
        vector_repo: IVectorRepo,
        event_repo: IEventRepo,
        storage_repo: IStorageRepo,
        file_repo: IFileRepo,
    ):

        llm = create_llm()

        self.campaign = CampaignService(campaign_repo)
        self.vectors = VectorService(vector_repo)
        self.events = EventService(event_repo)
        self.workspace = WorkspaceManager(storage_repo, settings.MINIO.bucket)

        self.graph = build_graph(
            llm,
            self.campaign,
            self.vectors,
            self.events,
            self.workspace,
            file_repo,
        )

    async def execute(
        self,
        campaign_id: str,
        pipeline: CampaignPipeline = CampaignPipeline.FULL,
    ):
        campaign = await self.campaign.get_by_id(campaign_id)

        await self.graph.ainvoke(
            init_state(campaign, pipeline),
        )
