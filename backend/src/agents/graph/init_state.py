from src.agents.state import AgentState


def init_state(
    conversation_id: str | None = None,
    user_prompt: str = "",
    message_id: str | None = None,
) -> AgentState:

    return {
        "conversation_id": conversation_id,
        "message_id": message_id,
        "user_prompt": user_prompt,
        "answer": "",
        "ads": [],
    }
