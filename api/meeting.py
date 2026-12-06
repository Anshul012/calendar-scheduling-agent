
from fastapi import APIRouter, HTTPException, Depends
from schemas.meeting_model import MeetingCreate, MeetingUpdate
from services.meeting_service import (
    get_meetings,
    get_meeting_by_id,
    create_meeting,
    update_meeting,
    delete_meeting
)
from dependencies.auth import get_current_user

router = APIRouter()
user = "DEV_USER"


# GET API - Fetch all meetings

@router.get("/meetings")
def get_meetings_api(
    current_user: dict = Depends(get_current_user)
):
    try:
        result = get_meetings(
            user_id=current_user["Idpk"]
        )

        return {
            "success": True,
            "data": result
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/meetings/{meeting_id}")
def get_meeting_by_id_api(
    meeting_id: int,
    current_user: dict = Depends(get_current_user)
):
    try:
        result = get_meeting_by_id(
            meeting_id=meeting_id,
            user_id=current_user["Idpk"]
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

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



# GET API - Fetch meeting by ID
@router.get("/meetings/{meeting_id}")
def fetch_meeting_by_id(
    meeting_id: int,
    current_user: dict = Depends(get_current_user)
):
    meeting = get_meeting_by_id(meeting_id)

    if meeting is None:
        raise HTTPException(
            status_code=404,
            detail="No Meeting Found"
        )

    return meeting


# POST API - Create a new meeting
@router.post("/meetings", status_code=201)
def add_meeting(
    meeting: MeetingCreate,
    current_user: dict = Depends(get_current_user)
):
    try:
        organizer_id = current_user["Idpk"]
        created_by = current_user["Name"]

        return create_meeting(
            meeting,
            organizer_id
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
def update_meeting_api(
    meeting_id: int,
    meeting: MeetingUpdate,
    current_user: dict = Depends(get_current_user)
):
    try:
        result = update_meeting(
            meeting_id=meeting_id,
            meeting=meeting,
            user_id=current_user["Idpk"]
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

    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



# DELETE API - Delete meeting

@router.delete("/meetings/{meeting_id}")
def delete_meeting_api(
    meeting_id: int,
    current_user: dict = Depends(get_current_user)
):
    try:
        result = delete_meeting(
            meeting_id=meeting_id,
            user_id=current_user["Idpk"]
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

    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
