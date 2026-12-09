import sqlite3
import tempfile
import unittest
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

import database.database as database_module
import database.migrations as migrations_module
import main


class PublicApiTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "api-test.db"
        self.database_patch = patch.object(
            database_module,
            "DATABASE_PATH",
            self.database_path
        )
        self.database_patch.start()
        migrations_module.run_migrations(self.database_path)
        with closing(sqlite3.connect(self.database_path)) as connection:
            with connection:
                connection.execute("""
                    INSERT INTO Users (Name, Email, IsActive)
                    VALUES ('Taylor Example', 'taylor@example.com', 1)
                """)
        self.migration_patch = patch.object(main, "run_migrations")
        self.migration_patch.start()
        self.client = TestClient(main.app)
        self.client.__enter__()

    def tearDown(self):
        self.client.__exit__(None, None, None)
        self.migration_patch.stop()
        self.database_patch.stop()
        self.temp_dir.cleanup()

    def test_meeting_routes_are_public(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        users_response = self.client.get("/users")
        self.assertEqual(users_response.status_code, 200)
        self.assertEqual(
            users_response.json()["users"][0]["email"],
            "taylor@example.com"
        )

        meetings_response = self.client.get("/meetings")
        self.assertEqual(meetings_response.status_code, 200)
        self.assertEqual(meetings_response.json()["count"], 0)

        start = datetime.now(timezone.utc) + timedelta(days=2)
        create_response = self.client.post("/meetings", json={
            "meeting_name": "Public planning",
            "start_time": start.isoformat(),
            "end_time": (start + timedelta(hours=1)).isoformat(),
            "organizer_name": "Taylor Example",
            "participants": []
        })
        self.assertEqual(create_response.status_code, 201)
        meeting_id = create_response.json()["data"]["meeting_id"]

        listed = self.client.get("/meetings").json()
        self.assertEqual(listed["count"], 1)
        self.assertEqual(listed["meetings"][0]["Idpk"], meeting_id)

        deleted = self.client.delete(f"/meetings/{meeting_id}")
        self.assertEqual(deleted.status_code, 200)
        self.assertEqual(self.client.get("/meetings").json()["count"], 0)


if __name__ == "__main__":
    unittest.main()
