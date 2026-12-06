from pydantic import BaseModel
from datetime import datetime


class MeetingUserMappingCreate(BaseModel):
    meeting_id: int
    user_id: int
    is_active: bool = True
    created_by: int


class MeetingUserMappingUpdate(BaseModel):
    meeting_id: int
    user_id: int
    is_active: bool
    created_by: int
    created_on: datetime
    modified_by: int
    modified_on: datetime