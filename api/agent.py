
from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel

from agents.calendar_schedular_agent import run_agent
from dependencies.auth import get_current_user 

router = APIRouter(
    prefix="/agent",
    tags=["Agent"]
)


class AgentRequest(BaseModel):
    prompt: str


@router.post("/chat")
async def chat_with_agent(
    request: Request,
    agent_request: AgentRequest,
    current_user: dict = Depends(get_current_user)
):

    try:
        authorization = request.headers.get("Authorization")

        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(
                status_code=401,
                detail="Authentication token missing"
            )

        access_token = authorization.split(" ", 1)[1]

        agent_response = await run_agent(
            user_prompt=agent_request.prompt,
            access_token=access_token
        )

        return {
            "success": True,
            "user_prompt": agent_request.prompt,
            "agent_response": agent_response
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
