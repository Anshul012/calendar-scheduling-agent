
import os
import httpx
from dotenv import load_dotenv
import json

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL")

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

# Tool Definition

CREATE_MEETING_TOOL = {
    "type": "function",
    "function": {
        "name": "create_meeting",
        "description": "Create a new meeting",
        "parameters": {
            "type": "object",
            "properties": {
                "meeting_name": {
                    "type": "string"
                },
                "start_time": {
                    "type": "string"
                },
                "end_time": {
                    "type": "string"
                },
                "scheduled_by": {
                    "type": "string"
                },
                "is_active": {
                    "type": "boolean"
                },
                "created_by": {
                    "type": "string"
                }
            },
            "required": [
                "meeting_name",
                "start_time",
                "end_time",
                "scheduled_by",
                "is_active",
                "created_by"
            ]
        }
    }
}

async def run_agent(user_prompt: str):

    if not OPENROUTER_API_KEY:
        raise ValueError("OpenRouter API key is missing")

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    messages = [
        {
            "role": "system",
            "content": """
            You are an intelligent Meeting Management Assistant.

            You help users manage their meetings.
            You can answer questions about meeting management.

            Be helpful and provide clear responses.
            """
        },
        {
            "role": "user",
            "content": user_prompt
        }
    ]

    payload = {
        "model": OPENROUTER_MODEL,
        "messages": messages,
        "tools": [CREATE_MEETING_TOOL],
        "tool_choice": "auto"        
    }

    async with httpx.AsyncClient(timeout=60.0) as client:

        response = await client.post(
            OPENROUTER_URL,
            headers=headers,
            json=payload
        )

        response.raise_for_status()

        result = response.json()

        assistant_message = result["choices"][0]["message"]

        tool_calls = assistant_message.get("tool_calls")

        if tool_calls:

            messages.append(assistant_message)

            for call in tool_calls:
                function_to_call = call["function"]["name"]
                arguments = json.loads(
                    call["function"]["arguments"]
                )

                if function_to_call == "create_meeting":
                    meeting_result = await execute_create_meeting(arguments)
                    messages.append({
                        "role": "tool",
                        "tool_call_id": call["id"],
                        "content": json.dumps(meeting_result)
                    })

                    final_payload = {
                        "model": OPENROUTER_MODEL,
                        "messages": messages
                    }

                    final_response = await client.post(
                        OPENROUTER_URL,
                        headers=headers,
                        json=final_payload
                    )

                    final_response.raise_for_status()

                    final_result = final_response.json()

                    return final_result["choices"][0]["message"]["content"]

                else:
                    return assistant_message.get("content", "")
            

            

async def execute_create_meeting(meeting_data):

    async with httpx.AsyncClient(timeout=30.0) as client:

        response = await client.post(
            "http://127.0.0.1:8000/meetings",
            json=meeting_data
        )

        response.raise_for_status()

        return response.json()