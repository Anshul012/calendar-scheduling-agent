from core.config import API_BASE_URL


def _api_url(resource, path=""):
    if not API_BASE_URL:
        raise RuntimeError("API_BASE_URL is not configured")
    return f"{API_BASE_URL.rstrip('/')}/{resource}{path}"


def _error_result(response):
    try:
        details = response.json()
    except ValueError:
        details = response.text
    return {
        "success": False,
        "status_code": response.status_code,
        "error": details
    }


async def execute_create_meeting(client, meeting_data):
    response = await client.post(
        _api_url("meetings"),
        json=meeting_data,
        headers={"Content-Type": "application/json"}
    )
    return _error_result(response) if response.is_error else response.json()


async def execute_get_meetings(client, meeting_filters):
    params = {
        key: meeting_filters[key]
        for key in ("start_date", "end_date")
        if meeting_filters.get(key)
    }
    response = await client.get(_api_url("meetings"), params=params)
    return _error_result(response) if response.is_error else response.json()


async def execute_get_users(client):
    response = await client.get(_api_url("users"))
    return _error_result(response) if response.is_error else response.json()


async def execute_delete_meeting(client, meeting_id):
    response = await client.delete(_api_url("meetings", f"/{meeting_id}"))
    if response.is_error:
        return _error_result(response)
    try:
        return response.json()
    except ValueError:
        return {"success": False, "error": response.text}
