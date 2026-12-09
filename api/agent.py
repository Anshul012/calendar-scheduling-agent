import logging
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

from agents.calendar_agent import run_agent
from core.api_errors import internal_server_error

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/agent", tags=["Agent"])


class ConversationMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class AgentRequest(BaseModel):
    prompt: str
    conversation_history: list[ConversationMessage] = Field(
        default_factory=list
    )


@router.post("/chat")
async def chat_with_agent(agent_request: AgentRequest):
    try:
        response = await run_agent(
            user_prompt=agent_request.prompt,
            conversation_history=[
                message.model_dump()
                for message in agent_request.conversation_history
            ]
        )
        return {
            "success": True,
            "user_prompt": agent_request.prompt,
            "agent_response": response
        }
    except Exception:
        raise internal_server_error(logger)
