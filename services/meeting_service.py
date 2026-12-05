
from database.database import get_db_connection
from datetime import datetime


# GET - Fetch all meetings
def get_meetings():

    connection = get_db_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("SELECT * FROM Meetings")

        meetings = cursor.fetchall()

        return [dict(meeting) for meeting in meetings]

    finally:
        connection.close()


# GET - Fetch meeting by ID
def get_meeting_by_id(meeting_id: int):

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM Meetings WHERE Idpk = ?",
            (meeting_id,)
        )

        meeting = cursor.fetchone()

        return dict(meeting) if meeting else None

    finally:
        connection.close()


# POST - Create a new meeting
def create_meeting(meeting):

    if meeting.end_time <= meeting.start_time:
        raise ValueError("End time must be after start time")

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO Meetings (
                MeetingName,
                StartTime,
                EndTime,
                ScheduledBy,
                IsActive,
                CreatedBy,
                CreatedOn
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            meeting.meeting_name,
            meeting.start_time.isoformat(),
            meeting.end_time.isoformat(),
            meeting.scheduled_by,
            int(meeting.is_active),
            meeting.created_by,
            datetime.now().isoformat()
        ))

        connection.commit()

        return {
            "message": "Meeting created successfully",
            "meeting_id": cursor.lastrowid
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
