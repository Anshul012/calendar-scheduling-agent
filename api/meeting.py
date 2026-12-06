
from fastapi import APIRouter, HTTPException
from schemas.meeting_model import MeetingCreate
from services.meeting_service import (
    get_meetings,
    get_meeting_by_id,
    create_meeting
)

router = APIRouter()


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
        return create_meeting(meeting)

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
