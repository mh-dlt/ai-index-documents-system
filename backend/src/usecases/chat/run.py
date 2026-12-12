from shared.repo.interface.campaign.i_campaign_repo import (
    ICampaignRepo,
)
from shared.repo.interface.campaign.i_vector_repo import (
    IVectorRepo,
)
from shared.usecases.campaign.vector import VectorService

from src.agents.graph.init_state import init_state
from src.agents.graph.workflow import build_graph
from src.repo.interface.chat.i_conversation_repo import (
    IConversationRepo,
)
from src.repo.interface.chat.i_message_repo import (
    IMessageRepo,
)
from src.schemas.chat.chat_input import MessageInput
from src.schemas.chat.chat_output import ChatOutput
from src.usecases.campaign.get_by_id import GetCampaign


class RunService:

    def __init__(
        self,
        campaign_repo: ICampaignRepo,
        conversation_repo: IConversationRepo,
        message_repo: IMessageRepo,
        vector_repo: IVectorRepo,
    ):

        self.get_campaign_usecase = GetCampaign(campaign_repo)
        self.conversation_repo = conversation_repo
        self.message_repo = message_repo
        self.vector_service = VectorService(vector_repo)

    async def execute(
        self,
        entity: MessageInput,
    ) -> ChatOutput:

        graph = build_graph(
            self.vector_service,
            self.conversation_repo,
            self.message_repo,
        )

        result = await graph.ainvoke(
            init_state(entity.conversation_id, entity.user_prompt, entity.message_id)
        )

        ads = []
        for i in result["ads"]:
            try:
                ads.append(await self.get_campaign_usecase.execute(i))
            except:
                ...
                
        return ChatOutput(
            conversation_id=result["conversation_id"],
            title=result["title"],
            answer=result["answer"],
            ads=ads,
        )
