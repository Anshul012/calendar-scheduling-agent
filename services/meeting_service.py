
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
def create_meeting(meeting, created_by):

    if meeting.end_time <= meeting.start_time:
        raise ValueError("End time must be after start time")

    connection = get_db_connection()

    try:
        cursor = connection.cursor()
        current_time = datetime.now().isoformat()

        cursor.execute("""
            INSERT INTO Meetings (
                MeetingName,
                StartTime,
                EndTime,
                ScheduledBy,
                IsActive,
                CreatedBy,
                CreatedOn,
                ModifiedBy,
                ModifiedOn
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            meeting.meeting_name,
            meeting.start_time.isoformat(),
            meeting.end_time.isoformat(),
            meeting.scheduled_by,
            1,
            created_by,
            current_time,
            created_by,   #Modified By is scheduled by
            current_time           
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


# PUT - Update a meeting based on a idpk provided


def update_meeting(meeting_id, meeting, updated_by):

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        # Step 1: Get existing meeting
        cursor.execute(
            "SELECT * FROM Meetings WHERE Idpk = ?",
            (meeting_id,)
        )

        existing_meeting = cursor.fetchone()

        if not existing_meeting:
            return None

        existing_meeting = dict(existing_meeting)

        # Step 2: Get only fields provided by the user
        update_data = meeting.model_dump(exclude_unset=True)

        if not update_data:
            return {"message": "No fields provided for update"}

        # Step 3: Validate updated meeting timings
        start_time = update_data.get(
            "start_time",
            datetime.fromisoformat(existing_meeting["StartTime"])
        )

        end_time = update_data.get(
            "end_time",
            datetime.fromisoformat(existing_meeting["EndTime"])
        )

        if start_time <= end_time and start_time == end_time:
            raise ValueError("End time must be after start time")

        if end_time <= start_time:
            raise ValueError("End time must be after start time")

        # Step 4: Map Pydantic fields to database columns
        column_mapping = {
            "meeting_name": "MeetingName",
            "start_time": "StartTime",
            "end_time": "EndTime",
            "scheduled_by": "ScheduledBy",
            "is_active": "IsActive"
        }

        update_fields = []
        values = []

        # Step 5: Generate dynamic UPDATE fields
        for field, value in update_data.items():

            column_name = column_mapping[field]

            update_fields.append(f"{column_name} = ?")

            if isinstance(value, datetime):
                value = value.isoformat()

            values.append(value)

        # Step 6: Update metadata
        update_fields.append("ModifiedBy = ?")
        values.append(updated_by)

        update_fields.append("ModifiedOn = ?")
        values.append(datetime.now().isoformat())

        # Step 7: Add Meeting ID
        values.append(meeting_id)

        # Step 8: Execute UPDATE query
        query = f"""
            UPDATE Meetings
            SET {', '.join(update_fields)}
            WHERE Idpk = ?
        """

        cursor.execute(query, values)

        connection.commit()

        return {"message": "Meeting updated successfully"}

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# Function to delete a meeting based on a idpk provided
def delete_meeting(meeting_id: int):

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM Meetings
            WHERE Idpk = ?
        """, (meeting_id,))

        if cursor.rowcount == 0:
            return None

        connection.commit()

        return {
            "message": "Meeting deleted successfully",
            "meeting_id": meeting_id
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
