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
from src.usecases.conversation.create import (
    CreateConversation,
)

from ._router import router


@router.post(
    "",
    status_code=200,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def create(
    conversation_repo: IConversationRepo = Depends(conversation_repo_depend),
):
    try:
        create_conversation_usecase = CreateConversation(conversation_repo)
        output = await create_conversation_usecase.execute()
        return output.model_dump(mode="json")
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))
