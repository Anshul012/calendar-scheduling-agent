
from fastapi import FastAPI, HTTPException
from database import get_db_connection

app = FastAPI()


# GET API
@app.get("/meetings")
def get_meetings():

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("SELECT * FROM Meeting")

        meetings = cursor.fetchall()

        return [dict(meeting) for meeting in meetings]

    finally:
        connection.close()


# GET API - with query parameter of the meeting id
@app.get("/meetings/{meeting_id}")
def get_meeting_by_id(meeting_id: int):

    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM Meeting WHERE Idpk = ?",
            (meeting_id,)
        )

        meeting = cursor.fetchone()

        if meeting is None:
            raise HTTPException(
                status_code=404,
                detail="No Meeting Found"
            )

        return dict(meeting)

    finally:
        connection.close()
