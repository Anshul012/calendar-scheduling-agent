import sqlite3
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import database.database as database_module
import database.migrations as migrations_module
from schemas.meeting_model import MeetingCreate
from services.meeting_service import (
    create_meeting,
    delete_meeting,
    get_meeting_by_id,
    get_meetings
)
from services.meeting_helpers import resolve_organizer


class MeetingServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "test.db"
        migrations_module.run_migrations(self.database_path)
        self.database_patch = patch.object(
            database_module,
            "DATABASE_PATH",
            self.database_path
        )
        self.database_patch.start()
        with closing(sqlite3.connect(self.database_path)) as connection:
            with connection:
                connection.executemany("""
                    INSERT INTO Users (Name, Email, IsActive)
                    VALUES (?, ?, 1)
                """, [
                    ("Avery Example", "avery@example.com"),
                    ("Jordan Example", "jordan@example.com"),
                    ("Avery Example", "avery.alt@example.com")
                ])

    def tearDown(self):
        self.database_patch.stop()
        self.temp_dir.cleanup()

    def make_meeting(self):
        start = datetime.now(timezone.utc) + timedelta(days=2)
        end = start + timedelta(hours=1)
        return MeetingCreate(
            meeting_name="Planning",
            start_time=start,
            end_time=end,
            organizer_name="Jordan Example",
            participants=["avery@example.com"]
        )

    def test_create_and_list_meetings_are_global(self):
        result = create_meeting(self.make_meeting())
        meetings = get_meetings()

        self.assertEqual(len(meetings), 1)
        self.assertEqual(meetings[0]["Idpk"], result["meeting_id"])
        self.assertEqual(meetings[0]["organizer"]["name"], "Jordan Example")
        self.assertEqual(
            meetings[0]["participants"][0]["email"],
            "avery@example.com"
        )

    def test_duplicate_organizer_names_require_email(self):
        with closing(sqlite3.connect(self.database_path)) as connection:
            connection.row_factory = sqlite3.Row
            with self.assertRaisesRegex(ValueError, "Multiple users named"):
                resolve_organizer(
                    connection.cursor(),
                    "Avery Example"
                )
            organizer = resolve_organizer(
                connection.cursor(),
                "Avery Example",
                "avery.alt@example.com"
            )
        self.assertEqual(organizer["Email"], "avery.alt@example.com")

    def test_any_caller_can_soft_delete_meeting(self):
        meeting_id = create_meeting(self.make_meeting())["meeting_id"]

        self.assertTrue(delete_meeting(meeting_id))
        self.assertIsNone(get_meeting_by_id(meeting_id))
        self.assertEqual(get_meetings(), [])

    def test_migrations_create_existing_schema_tables(self):
        with closing(sqlite3.connect(self.database_path)) as connection:
            tables = {
                row[0]
                for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table'"
                )
            }
        self.assertTrue(
            {"Users", "Meetings", "MeetingUserMapping"}.issubset(tables)
        )


if __name__ == "__main__":
    unittest.main()
