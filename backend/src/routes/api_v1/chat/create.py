from fastapi import Depends, HTTPException
from shared.infra.exceptions.exceptions import (
    AppBaseException,
)
from shared.repo.interface.campaign.i_campaign_repo import (
    ICampaignRepo,
)
from shared.repo.interface.campaign.i_vector_repo import (
    IVectorRepo,
)

from src.repo.interface.chat.i_conversation_repo import (
    IConversationRepo,
)
from src.repo.interface.chat.i_message_repo import (
    IMessageRepo,
)
from src.routes.depends.repo.campaign_repo_depend import (
    campaign_repo_depend,
)
from src.routes.depends.repo.chat_repo_depend import (
    conversation_repo_depend,
    message_repo_depend,
)
from src.routes.depends.repo.vector_repo_depend import (
    vector_repo_depend,
)
from src.routes.http_response.responses import (
    ResponseMessage,
)
from src.schemas.chat.chat_input import MessageInput
from src.usecases.chat.run import RunService

from ._router import router


@router.post(
    "",
    status_code=200,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def create(
    entity: MessageInput,
    vector_repo: IVectorRepo = Depends(vector_repo_depend),
    conversation_repo: IConversationRepo = Depends(conversation_repo_depend),
    message_repo: IMessageRepo = Depends(message_repo_depend),
    campaign_repo: ICampaignRepo = Depends(campaign_repo_depend),
):
    try:
        run_usecase = RunService(campaign_repo, conversation_repo, message_repo, vector_repo)
        output = await run_usecase.execute(entity)
        return output.model_dump(mode="json")
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))
