import sqlite3
from pathlib import Path

from core.config import DATABASE_PATH, PROJECT_ROOT

MIGRATIONS_DIRECTORY = PROJECT_ROOT / "migrations"


def run_migrations(database_path: Path = DATABASE_PATH) -> None:
    database_path = Path(database_path)
    database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database_path)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("""
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version TEXT PRIMARY KEY,
                applied_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        for migration_path in sorted(MIGRATIONS_DIRECTORY.glob("*.sql")):
            version = migration_path.stem
            applied = connection.execute(
                "SELECT 1 FROM schema_migrations WHERE version = ?",
                (version,)
            ).fetchone()
            if applied:
                continue

            connection.executescript(
                migration_path.read_text(encoding="utf-8")
            )
            connection.execute(
                "INSERT INTO schema_migrations (version) VALUES (?)",
                (version,)
            )
            connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
