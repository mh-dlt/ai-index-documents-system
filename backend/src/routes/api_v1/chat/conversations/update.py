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
from src.schemas.chat.chat_input import (
    UpdateConversationInput,
)
from src.usecases.conversation.update import (
    UpdateConversation,
)

from ._router import router


@router.patch(
    "/{conversation_id}",
    status_code=200,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def update(
    conversation_id: str,
    entity: UpdateConversationInput,
    conversation_repo: IConversationRepo = Depends(conversation_repo_depend),
):
    entity.id = conversation_id

    try:
        update_conversation_usecase = UpdateConversation(conversation_repo)
        output = await update_conversation_usecase.execute(entity)
        return output.model_dump(mode="json")
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))
