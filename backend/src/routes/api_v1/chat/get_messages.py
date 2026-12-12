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
from src.schemas.filter.message_filter_criteria import (
    MessageFilterCriteria,
)
from src.usecases.message.get_by_criteria import GetMessages

from ._router import router


@router.get(
    "/{conversation_id}",
    status_code=200,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def get_messages(
    conversation_id: str,
    message_repo: IMessageRepo = Depends(message_repo_depend),
    limit: int = Query(ge=1, le=200, default=50),
):
    try:
        get_messages_usecase = GetMessages(message_repo)
        outputs_list = await get_messages_usecase.execute(
            MessageFilterCriteria(
                conversation_id=conversation_id,
                limit=limit,
            )
        )
        return [ output.model_dump(mode="json") for output in outputs_list ]
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))
