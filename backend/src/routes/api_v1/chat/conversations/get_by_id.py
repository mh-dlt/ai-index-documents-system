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
from src.usecases.conversation.get_by_id import (
    GetConversation,
)

from ._router import router


@router.get(
    "/{conversation_id}",
    status_code=200,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def get_by_id(
    conversation_id: str,
    conversation_repo: IConversationRepo = Depends(conversation_repo_depend),
):
    try:
        get_conversation_usecase = GetConversation(conversation_repo)
        output = await get_conversation_usecase.execute(conversation_id)
        return output.model_dump(mode="json")
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))
