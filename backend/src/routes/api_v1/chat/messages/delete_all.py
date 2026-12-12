from fastapi import Depends, HTTPException, Query
from shared.infra.exceptions.exceptions import (
    AppBaseException,
)

from src.repo.interface.chat.i_message_repo import (
    IMessageRepo,
)
from src.routes.depends.repo.chat_repo_depend import (
    message_repo_depend,
)
from src.routes.http_response.responses import (
    ResponseMessage,
)
from src.usecases.message.delete_all import DeleteMessages

from ._router import router


@router.delete(
    "/all",
    status_code=200,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def delete_all(
    conversation_id: str = Query(...),
    message_repo: IMessageRepo = Depends(message_repo_depend),
):
    try:
        delete_all_messages_usecase = DeleteMessages(message_repo)
        return await delete_all_messages_usecase.execute(conversation_id)
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))
