
from fastapi import APIRouter, HTTPException
from schemas.meeting_model import MeetingCreate, MeetingUpdate
from services.meeting_service import (
    get_meetings,
    get_meeting_by_id,
    create_meeting,
    update_meeting,
    delete_meeting
)

router = APIRouter()
user = "DEV_USER"


# GET API - Fetch all meetings
@router.get("/meetings")
def fetch_meetings():
    return get_meetings()


# GET API - Fetch meeting by ID
@router.get("/meetings/{meeting_id}")
def fetch_meeting_by_id(meeting_id: int):

    meeting = get_meeting_by_id(meeting_id)

    if meeting is None:
        raise HTTPException(
            status_code=404,
            detail="No Meeting Found"
        )

    return meeting


# POST API - Create a new meeting
@router.post("/meetings", status_code=201)
def add_meeting(meeting: MeetingCreate):

    try:
        return create_meeting(
            meeting,
            created_by=user
        )

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception as e:
        print("ERROR WHILE CREATING MEETING:", str(e))
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

# PUT API - Update meeting
@router.put("/meetings/{meeting_id}")
def update_meeting_api(meeting_id: int, meeting: MeetingUpdate):

    try:
        result = update_meeting(
            meeting_id,
            meeting,
            updated_by=user
        )

        if result is None:
            raise HTTPException(
                status_code=404,
                detail="Meeting not found"
            )

        return {
            "success": True,
            "data": result
        }

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

# DELETE API - Delete meeting
@router.delete("/meetings/{meeting_id}")
def delete_meeting_api(meeting_id: int):

    try:
        result = delete_meeting(meeting_id)

        if result is None:
            raise HTTPException(
                status_code=404,
                detail="Meeting not found"
            )

        return {
            "success": True,
            "data": result
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))