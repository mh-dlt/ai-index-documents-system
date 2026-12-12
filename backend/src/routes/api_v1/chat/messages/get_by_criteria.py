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
    "/all",
    status_code=200,
    responses={
        **ResponseMessage.HTTP_500_INTERNAL_SERVER_ERROR("Internal server error"),
    }
)
async def get_by_criteria(
    criteria: MessageFilterCriteria = Query(...),
    message_repo: IMessageRepo = Depends(message_repo_depend),
):
    try:
        get_all_messages_usecase = GetMessages(message_repo)
        outputs_list = await get_all_messages_usecase.execute(criteria)
        return [ output.model_dump(mode="json") for output in outputs_list ]
    except AppBaseException as ex:
        raise HTTPException(status_code=ex.status_code, detail=str(ex))
