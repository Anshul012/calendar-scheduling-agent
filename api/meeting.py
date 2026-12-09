import logging
from datetime import date

from fastapi import APIRouter, HTTPException, Query

from core.api_errors import internal_server_error
from core.datetime_utils import validate_date_range
from schemas.meeting_model import MeetingCreate, MeetingUpdate
from services.meeting_service import (
    create_meeting,
    delete_meeting,
    get_meeting_by_id,
    get_meetings,
    update_meeting
)

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Meetings"])


@router.get("/meetings")
def read_meetings(
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None)
):
    try:
        validate_date_range(start_date, end_date)
        meetings = get_meetings(start_date, end_date)
        return {
            "success": True,
            "count": len(meetings),
            "meetings": meetings
        }
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except Exception:
        raise internal_server_error(logger)


@router.get("/meetings/{meeting_id}")
def read_meeting(meeting_id: int):
    try:
        meeting = get_meeting_by_id(meeting_id)
        if meeting is None:
            raise HTTPException(status_code=404, detail="Meeting not found")
        return {"success": True, "data": meeting}
    except HTTPException:
        raise
    except Exception:
        raise internal_server_error(logger)


@router.post("/meetings", status_code=201)
def add_meeting(meeting: MeetingCreate):
    try:
        return {"success": True, "data": create_meeting(meeting)}
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except Exception:
        raise internal_server_error(logger)


@router.put("/meetings/{meeting_id}")
def edit_meeting(meeting_id: int, meeting: MeetingUpdate):
    try:
        result = update_meeting(meeting_id, meeting)
        if result is None:
            raise HTTPException(status_code=404, detail="Meeting not found")
        return {"success": True, "data": result}
    except HTTPException:
        raise
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except Exception:
        raise internal_server_error(logger)


@router.delete("/meetings/{meeting_id}")
def remove_meeting(meeting_id: int):
    try:
        if not delete_meeting(meeting_id):
            raise HTTPException(status_code=404, detail="Meeting not found")
        return {
            "success": True,
            "data": {"message": "Meeting deleted successfully"}
        }
    except HTTPException:
        raise
    except Exception:
        raise internal_server_error(logger)
