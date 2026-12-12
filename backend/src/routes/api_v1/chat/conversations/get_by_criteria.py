from fastapi import Depends, HTTPException
from shared.infra.exceptions.exceptions import (
    AppBaseException,
)

from src.repo.interface.chat.i_conversation_repo import (
    IConversationRepo,
)
from src.routes.depends.repo.chat_repo_depend import (
    conversation_repo_depend,
)
from src.routes.http_response.responses import (
    ResponseMessage,
)
from src.usecases.conversation.get_by_criteria import (
    GetConversations,
)

from ._router import router


@router.get(
    "/all",
    status_code=200,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def get_by_criteria(
    conversation_repo: IConversationRepo = Depends(conversation_repo_depend),
):
    try:
        get_all_conversations_usecase = GetConversations(conversation_repo)
        outputs_list = await get_all_conversations_usecase.execute()
        return [ output.model_dump(mode="json") for output in outputs_list ]
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))
