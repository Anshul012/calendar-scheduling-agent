from datetime import datetime

from pydantic import BaseModel, Field


class MeetingCreate(BaseModel):
    meeting_name: str
    start_time: datetime
    end_time: datetime
    organizer_name: str
    organizer_email: str | None = None
    participants: list[str] = Field(description="Participant email addresses")
    description: str | None = None


class MeetingUpdate(BaseModel):
    meeting_name: str | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    description: str | None = None
    participants: list[str] | None = None
