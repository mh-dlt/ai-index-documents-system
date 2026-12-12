import asyncio

from fastapi import Depends, WebSocket, WebSocketDisconnect

from src.repo.interface.chat.i_conversation_repo import (
    IConversationRepo,
)
from src.routes.depends.repo.chat_repo_depend import (
    conversation_repo_depend,
)
from src.usecases.conversation.get_by_criteria import (
    GetConversations,
)

from ._router import router

POLL_INTERVAL_SECONDS = 0.5

@router.websocket("/ws")
async def stream_conversations(
    websocket: WebSocket,
    conversation_repo: IConversationRepo = Depends(conversation_repo_depend),
):
    usecase = GetConversations(conversation_repo)

    await websocket.accept()

    try:
        while True:
            # A transient repository error must not kill the stream:
            # skip this cycle and keep polling.
            try:
                conversations = await usecase.execute()
            except Exception:
                conversations = []

            conversations_json = [
                conversation.model_dump(mode="json")
                for conversation in conversations
            ]

            await websocket.send_json(
                {
                    "type": "snapshot",
                    "conversations": conversations_json,
                }
            )

            await asyncio.sleep(POLL_INTERVAL_SECONDS)

    except WebSocketDisconnect:
        return
