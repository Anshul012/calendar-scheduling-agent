
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from agents.calendar_schedular_agent import run_agent

router = APIRouter(
    prefix="/agent",
    tags=["Agent"]
)


class AgentRequest(BaseModel):
    prompt: str


@router.post("/chat")
async def chat_with_agent(request: AgentRequest):

    try:
        agent_response = await run_agent(request.prompt)

        return {
            "success": True,
            "user_prompt": request.prompt,
            "agent_response": agent_response
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

