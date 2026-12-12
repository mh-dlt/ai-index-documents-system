from typing import Annotated

from fastapi import Depends
from pymongo.asynchronous.mongo_client import (
    AsyncMongoClient,
)

from src.repo.interface.chat.i_conversation_repo import (
    IConversationRepo,
)
from src.repo.interface.chat.i_message_repo import (
    IMessageRepo,
)
from src.repo.mongodb.chat.conversation_repo import (
    ConversationRepo,
)
from src.repo.mongodb.chat.message_repo import MessageRepo
from src.routes.depends.mongo_db_depend import (
    mongo_db_client_depend,
)


def conversation_repo_depend(
    db_client: Annotated[AsyncMongoClient, Depends(mongo_db_client_depend)],
) -> IConversationRepo:
    return ConversationRepo()


def message_repo_depend(
    db_client: Annotated[AsyncMongoClient, Depends(mongo_db_client_depend)],
) -> IMessageRepo:
    return MessageRepo()
