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
from src.usecases.conversation.delete_all import (
    DeleteConversations,
)

from ._router import router


@router.delete(
    "/all",
    status_code=200,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def delete_all(
    conversation_repo: IConversationRepo = Depends(conversation_repo_depend),
):
    try:
        delete_all_conversations_usecase = DeleteConversations(conversation_repo)
        return await delete_all_conversations_usecase.execute()
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))
