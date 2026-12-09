from datetime import datetime

from core.datetime_utils import now_iso, validate_meeting_times
from database.database import database_session
from repositories.meeting_repository import find_attendee_conflicts
from services.meeting_helpers import (
    attach_meeting_people,
    normalize_participant_emails,
    resolve_organizer,
    resolve_participant_ids
)

SYSTEM_ACTOR = "Calendar Scheduling Agent"


def get_meetings(start_date=None, end_date=None):
    with database_session() as connection:
        cursor = connection.cursor()
        query = """
            SELECT m.*
            FROM Meetings m
            WHERE m.IsActive = 1
        """
        params = []
        if start_date:
            query += " AND DATE(m.StartTime) >= DATE(?)"
            params.append(start_date.isoformat())
        if end_date:
            query += " AND DATE(m.StartTime) <= DATE(?)"
            params.append(end_date.isoformat())
        query += " ORDER BY m.StartTime DESC"
        meetings = [
            dict(row)
            for row in cursor.execute(query, tuple(params)).fetchall()
        ]
        return attach_meeting_people(cursor, meetings)


def get_meeting_by_id(meeting_id):
    with database_session() as connection:
        cursor = connection.cursor()
        row = cursor.execute("""
            SELECT * FROM Meetings
            WHERE Idpk = ? AND IsActive = 1
        """, (meeting_id,)).fetchone()
        if not row:
            return None
        return attach_meeting_people(cursor, [dict(row)])[0]


def create_meeting(meeting):
    start_time, end_time = validate_meeting_times(
        meeting.start_time,
        meeting.end_time
    )
    participant_emails = normalize_participant_emails(
        meeting.participants
    )

    with database_session(commit=True) as connection:
        cursor = connection.cursor()
        organizer = resolve_organizer(
            cursor,
            meeting.organizer_name,
            meeting.organizer_email
        )
        participant_ids = resolve_participant_ids(
            cursor,
            participant_emails
        )
        attendee_ids = list(dict.fromkeys(
            [organizer["Idpk"], *participant_ids]
        ))
        current_time = now_iso()

        conflicts = find_attendee_conflicts(
            cursor,
            attendee_ids,
            start_time.isoformat(),
            end_time.isoformat()
        )
        if conflicts:
            raise ValueError(
                "One or more attendees already have a meeting "
                "scheduled during this time"
            )

        cursor.execute("""
            INSERT INTO Meetings (
                MeetingName, StartTime, EndTime, ScheduledBy, IsActive,
                CreatedBy, CreatedOn, ModifiedBy, ModifiedOn, Description
            )
            VALUES (?, ?, ?, ?, 1, ?, ?, ?, ?, ?)
        """, (
            meeting.meeting_name,
            start_time.isoformat(),
            end_time.isoformat(),
            organizer["Idpk"],
            organizer["Name"],
            current_time,
            organizer["Name"],
            current_time,
            meeting.description
        ))
        meeting_id = cursor.lastrowid

        cursor.executemany("""
            INSERT INTO MeetingUserMapping (
                MeetingId, UserId, IsActive, CreatedBy, CreatedOn,
                ModifiedBy, ModifiedOn, IsOrganizer
            )
            VALUES (?, ?, 1, ?, ?, ?, ?, ?)
        """, [
            (
                meeting_id,
                user_id,
                organizer["Name"],
                current_time,
                organizer["Name"],
                current_time,
                int(user_id == organizer["Idpk"])
            )
            for user_id in attendee_ids
        ])
        return {
            "message": "Meeting created successfully",
            "meeting_id": meeting_id,
            "attendees": attendee_ids
        }


def update_meeting(meeting_id, meeting):
    update_data = meeting.model_dump(exclude_unset=True)
    if not update_data:
        return {"message": "No fields provided for update"}

    with database_session(commit=True) as connection:
        cursor = connection.cursor()
        existing = cursor.execute("""
            SELECT * FROM Meetings
            WHERE Idpk = ? AND IsActive = 1
        """, (meeting_id,)).fetchone()
        if not existing:
            return None
        existing = dict(existing)

        for field in ("start_time", "end_time"):
            if field in update_data and update_data[field] is None:
                raise ValueError(f"{field} cannot be null")

        start_time = update_data.get(
            "start_time",
            datetime.fromisoformat(existing["StartTime"])
        )
        end_time = update_data.get(
            "end_time",
            datetime.fromisoformat(existing["EndTime"])
        )
        start_time, end_time = validate_meeting_times(
            start_time,
            end_time,
            require_future=(
                "start_time" in update_data or "end_time" in update_data
            )
        )

        cursor.execute("""
            SELECT UserId FROM MeetingUserMapping
            WHERE MeetingId = ? AND IsActive = 1
        """, (meeting_id,))
        existing_attendees = {
            row["UserId"] for row in cursor.fetchall()
        }
        organizer_id = existing["ScheduledBy"]
        existing_attendees.add(organizer_id)

        if "participants" in update_data:
            emails = normalize_participant_emails(
                update_data["participants"]
            )
            new_attendees = set(resolve_participant_ids(cursor, emails))
            new_attendees.add(organizer_id)
        else:
            new_attendees = existing_attendees

        conflicts = find_attendee_conflicts(
            cursor,
            new_attendees,
            start_time.isoformat(),
            end_time.isoformat(),
            exclude_meeting_id=meeting_id
        )
        if conflicts:
            raise ValueError(
                "One or more attendees already have another "
                "meeting scheduled during this time"
            )

        column_mapping = {
            "meeting_name": "MeetingName",
            "start_time": "StartTime",
            "end_time": "EndTime",
            "description": "Description"
        }
        fields = []
        values = []
        for field, value in update_data.items():
            if field == "participants":
                continue
            if field not in column_mapping:
                raise ValueError(f"Invalid update field: {field}")
            if value is None and field != "description":
                raise ValueError(f"{field} cannot be null")
            if field == "start_time":
                value = start_time
            elif field == "end_time":
                value = end_time
            if isinstance(value, datetime):
                value = value.isoformat()
            fields.append(f"{column_mapping[field]} = ?")
            values.append(value)

        if fields or "participants" in update_data:
            fields.extend(["ModifiedBy = ?", "ModifiedOn = ?"])
            values.extend([SYSTEM_ACTOR, now_iso()])
            values.append(meeting_id)
            cursor.execute(
                "UPDATE Meetings SET "
                + ", ".join(fields)
                + " WHERE Idpk = ? AND IsActive = 1",
                tuple(values)
            )

        if "participants" in update_data:
            removed = existing_attendees - new_attendees
            for user_id in removed:
                cursor.execute("""
                    UPDATE MeetingUserMapping
                    SET IsActive = 0, ModifiedBy = ?, ModifiedOn = ?
                    WHERE MeetingId = ? AND UserId = ? AND IsActive = 1
                """, (SYSTEM_ACTOR, now_iso(), meeting_id, user_id))

            for user_id in new_attendees:
                mapping = cursor.execute("""
                    SELECT Idpk, IsActive FROM MeetingUserMapping
                    WHERE MeetingId = ? AND UserId = ?
                """, (meeting_id, user_id)).fetchone()
                if mapping:
                    cursor.execute("""
                        UPDATE MeetingUserMapping
                        SET IsActive = 1, IsOrganizer = ?, ModifiedBy = ?,
                            ModifiedOn = ?
                        WHERE Idpk = ?
                    """, (
                        int(user_id == organizer_id),
                        SYSTEM_ACTOR,
                        now_iso(),
                        mapping["Idpk"]
                    ))
                else:
                    current_time = now_iso()
                    cursor.execute("""
                        INSERT INTO MeetingUserMapping (
                            MeetingId, UserId, IsActive, CreatedBy, CreatedOn,
                            ModifiedBy, ModifiedOn, IsOrganizer
                        )
                        VALUES (?, ?, 1, ?, ?, ?, ?, ?)
                    """, (
                        meeting_id,
                        user_id,
                        SYSTEM_ACTOR,
                        current_time,
                        SYSTEM_ACTOR,
                        current_time,
                        int(user_id == organizer_id)
                    ))

        return {
            "message": "Meeting updated successfully",
            "meeting_id": meeting_id,
            "attendees": sorted(new_attendees)
        }


def delete_meeting(meeting_id):
    with database_session(commit=True) as connection:
        cursor = connection.cursor()
        result = cursor.execute("""
            UPDATE Meetings
            SET IsActive = 0, ModifiedBy = ?, ModifiedOn = ?
            WHERE Idpk = ? AND IsActive = 1
        """, (SYSTEM_ACTOR, now_iso(), meeting_id))
        return result.rowcount > 0
