from fastapi import Depends, HTTPException
from shared.infra.exceptions.exceptions import (
    AppBaseException,
)

from src.repo.interface.chat.i_conversation_repo import (
    IConversationRepo,
)
from src.repo.interface.chat.i_message_repo import (
    IMessageRepo,
)
from src.routes.depends.repo.chat_repo_depend import (
    conversation_repo_depend,
    message_repo_depend,
)
from src.routes.http_response.responses import (
    ResponseMessage,
)
from src.usecases.conversation.delete_by_id import (
    DeleteConversation,
)

from ._router import router


@router.delete(
    "/{conversation_id}",
    status_code=200,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def delete_by_id(
    conversation_id: str,
    conversation_repo: IConversationRepo = Depends(conversation_repo_depend),
    message_repo: IMessageRepo = Depends(message_repo_depend),
):
    try:
        delete_conversation_usecase = DeleteConversation(conversation_repo, message_repo)
        return await delete_conversation_usecase.execute(conversation_id)
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))
