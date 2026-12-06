from pydantic import BaseModel
from datetime import datetime

class MeetingCreate(BaseModel):
    meeting_name: str
    start_time: datetime
    end_time: datetime
    scheduled_by: str

class MeetingUpdate(BaseModel):
    meeting_name: str | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    scheduled_by: str | None = None
    is_active: bool | None = None 