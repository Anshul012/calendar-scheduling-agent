CREATE_MEETING_TOOL = {
    "type": "function",
    "function": {
        "name": "create_meeting",
        "description": (
            "Create a meeting after collecting its name, start and end time, "
            "organizer name, and participant email addresses. Look up people "
            "using get_users; do not invent names or email addresses."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "meeting_name": {"type": "string"},
                "start_time": {
                    "type": "string",
                    "description": "ISO 8601 date-time"
                },
                "end_time": {
                    "type": "string",
                    "description": "ISO 8601 date-time"
                },
                "organizer_name": {
                    "type": "string",
                    "description": "Organizer's exact name in the user directory"
                },
                "organizer_email": {
                    "type": "string",
                    "description": (
                        "Optional email to distinguish users with the same name"
                    )
                },
                "description": {"type": ["string", "null"]},
                "participants": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Participant email addresses"
                }
            },
            "required": [
                "meeting_name",
                "start_time",
                "end_time",
                "organizer_name",
                "participants"
            ],
            "additionalProperties": False
        }
    }
}

GET_MEETINGS_TOOL = {
    "type": "function",
    "function": {
        "name": "get_meetings",
        "description": (
            "Retrieve all active meetings or filter them by date. Never expose "
            "database IDs or audit metadata. Summarize relevant meeting fields."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "start_date": {"type": "string", "description": "YYYY-MM-DD"},
                "end_date": {"type": "string", "description": "YYYY-MM-DD"}
            },
            "required": [],
            "additionalProperties": False
        }
    }
}

GET_USERS_TOOL = {
    "type": "function",
    "function": {
        "name": "get_users",
        "description": (
            "Retrieve active user names and email addresses for organizer "
            "resolution or participant lookup. Do not expose internal IDs."
        ),
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        }
    }
}

DELETE_MEETING_TOOL = {
    "type": "function",
    "function": {
        "name": "delete_meeting",
        "description": (
            "Delete a meeting only after the user explicitly confirms. First "
            "identify it with get_meetings; ask which one if the match is not "
            "unique."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "meeting_id": {"type": "integer"}
            },
            "required": ["meeting_id"],
            "additionalProperties": False
        }
    }
}
