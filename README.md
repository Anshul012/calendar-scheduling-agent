# Calendar Scheduling Agent (No Login)

This is a separate, no-login version of the Calendar Scheduling Agent. It uses
FastAPI, Pydantic, and Python's built-in `sqlite3` module. It does not use
SQLAlchemy, JWTs, cookies, or authentication dependencies. The app creates its
own `calendar_scheduling_agent.db` file and does not read the database in the
original project.

## Run locally

From this directory, create and activate a virtual environment, then install
dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create a `.env` file with your OpenRouter configuration:

```text
OPENROUTER_API_KEY=your-key
OPENROUTER_MODEL=your-model
API_BASE_URL=http://127.0.0.1:8000
```

Start the app:

```powershell
uvicorn main:app --reload
```

Open `http://127.0.0.1:8000`. The first app startup initializes the SQLite
schema. FastAPI's interactive API docs are available at `/docs`.

## Add directory users

Organizers and participants must exist as active rows in the `Users` table.
The new database starts with the schema only; it does not copy user or meeting
data from the original application. Add directory entries directly with
SQLite, for example:

```powershell
python -c "import sqlite3; c=sqlite3.connect('calendar_scheduling_agent.db'); c.execute('INSERT INTO Users (Name, Email, IsActive) VALUES (?, ?, 1)', ('Alex Example', 'alex@example.com')); c.commit(); c.close()"
```

During chat-based meeting creation, provide the organizer's name. If more than
one active directory user has that name, identify the organizer by email. The
agent looks up participant names in the same directory and uses their email
addresses.

## Behavior and safety

- Meeting list, detail, create, update, and delete APIs have no login or
  ownership checks. Any caller who can reach the app can view and change its
  meetings.
- Deletion is a soft delete (`Meetings.IsActive = 0`), preserving the existing
  project behavior.
- Meeting time, participant-directory, and scheduling-conflict checks remain;
  they are business rules, not user authentication.
- The database is independent from the original project and has the same
  `Users`, `Meetings`, and `MeetingUserMapping` table structure.
- Run this only on a trusted local/private network. Do not expose the app
  directly to the public internet.

## Tests

Run the unit tests from this directory:

```powershell
python -m unittest discover -s tests
```
