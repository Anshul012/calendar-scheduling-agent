from pydantic import BaseModel
from datetime import datetime

class MeetingCreate(BaseModel):
    meeting_name: str
    start_time: datetime
    end_time: datetime
    scheduled_by: str
    is_active: bool = True
    created_by: str