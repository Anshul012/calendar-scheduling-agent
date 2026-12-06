from database.database import get_db_connection
from datetime import datetime

# GET - Fetch all meeting user mappings
def get_meeting_user_mappings():

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("SELECT * FROM MeetingUserMapping")

        mappings = cursor.fetchall()

        return [dict(mapping) for mapping in mappings]

    finally:
        connection.close()


# GET - Fetch meeting user mapping by ID
def get_meeting_user_mapping_by_id(mapping_id: int):

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM MeetingUserMapping WHERE Idpk = ?",
            (mapping_id,)
        )

        mapping = cursor.fetchone()

        return dict(mapping) if mapping else None

    finally:
        connection.close()

# POST - Create a new meeting user mapping
def create_meeting_user_mapping(mapping):

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO MeetingUserMapping (
                MeetingId,
                UserId,
                IsActive,
                CreatedBy,
                CreatedOn
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            mapping.meeting_id,
            mapping.user_id,
            int(mapping.is_active),
            mapping.created_by,
            datetime.now().isoformat()
        ))

        connection.commit()

        return {
            "message": "Meeting user mapping created successfully",
            "mapping_id": cursor.lastrowid
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

# PUT - Update an existing meeting user mapping
def update_meeting_user_mapping(mapping_id: int, mapping):

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE MeetingUserMapping
            SET
                MeetingId = ?,
                UserId = ?,
                IsActive = ?,
                CreatedBy = ?,
                CreatedOn = ?,
                ModifiedBy = ?,
                ModifiedOn = ?
            WHERE Idpk = ?
        """, (
            mapping.meeting_id,
            mapping.user_id,
            int(mapping.is_active),
            mapping.created_by,
            mapping.created_on.isoformat(),
            mapping.modified_by,
            datetime.now().isoformat(),
            mapping_id
        ))

        if cursor.rowcount == 0:
            return None

        connection.commit()

        return {
            "message": "Meeting user mapping updated successfully",
            "mapping_id": mapping_id
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# DELETE - Delete a meeting user mapping
def delete_meeting_user_mapping(mapping_id: int):

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM MeetingUserMapping
            WHERE Idpk = ?
        """, (mapping_id,))

        if cursor.rowcount == 0:
            return None

        connection.commit()

        return {
            "message": "Meeting user mapping deleted successfully",
            "mapping_id": mapping_id
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()