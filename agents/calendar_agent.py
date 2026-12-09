import json

import httpx

from agents.meeting_tool_client import (
    execute_create_meeting,
    execute_delete_meeting,
    execute_get_meetings,
    execute_get_users
)
from agents.system_prompt import get_system_prompt
from agents.tool_definitions import (
    CREATE_MEETING_TOOL,
    DELETE_MEETING_TOOL,
    GET_MEETINGS_TOOL,
    GET_USERS_TOOL
)
from core.config import OPENROUTER_API_KEY, OPENROUTER_MODEL, OPENROUTER_URL


async def run_agent(user_prompt: str, conversation_history: list[dict]):
    if not OPENROUTER_API_KEY:
        raise ValueError("OpenRouter API key is missing")
    if not OPENROUTER_MODEL:
        raise ValueError("OpenRouter model is missing")

    messages = [
        get_system_prompt(),
        *conversation_history,
        {"role": "user", "content": user_prompt}
    ]
    tools = [
        CREATE_MEETING_TOOL,
        GET_MEETINGS_TOOL,
        GET_USERS_TOOL,
        DELETE_MEETING_TOOL
    ]
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        for _ in range(10):
            response = await client.post(
                OPENROUTER_URL,
                headers=headers,
                json={
                    "model": OPENROUTER_MODEL,
                    "messages": messages,
                    "tools": tools,
                    "tool_choice": "auto"
                }
            )
            response.raise_for_status()
            assistant_message = response.json()["choices"][0]["message"]
            tool_calls = assistant_message.get("tool_calls")
            if not tool_calls:
                return assistant_message.get("content", "")

            messages.append(assistant_message)
            for call in tool_calls:
                name = call["function"]["name"]
                arguments = json.loads(call["function"]["arguments"])
                if name == "create_meeting":
                    result = await execute_create_meeting(client, arguments)
                elif name == "get_meetings":
                    result = await execute_get_meetings(client, arguments)
                elif name == "get_users":
                    result = await execute_get_users(client)
                elif name == "delete_meeting":
                    result = await execute_delete_meeting(
                        client,
                        arguments["meeting_id"]
                    )
                else:
                    result = {
                        "success": False,
                        "message": f"Unknown tool: {name}"
                    }
                messages.append({
                    "role": "tool",
                    "tool_call_id": call["id"],
                    "content": json.dumps(result)
                })
    return "Unable to complete the requested operation."
