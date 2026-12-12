from fastapi import Depends, HTTPException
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
from src.usecases.message.delete_by_id import DeleteMessage

from ._router import router


@router.delete(
    "/{message_id}",
    status_code=200,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def delete_by_id(
    message_id: str,
    message_repo: IMessageRepo = Depends(message_repo_depend),
):
    try:
        delete_message_usecase = DeleteMessage(message_repo)
        return await delete_message_usecase.execute(message_id)
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))
