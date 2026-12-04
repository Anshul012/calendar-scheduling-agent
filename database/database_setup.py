
import sqlite3

def create_database():
    # Connect to SQLite database
    # Creates the database file if it doesn't exist
    connection = sqlite3.connect("calendar_schedular_agent.db")

    # Enable foreign key constraints
    connection.execute("PRAGMA foreign_keys = ON")

    cursor = connection.cursor()

    # 1. Meeting Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Meeting (
            Idpk INTEGER PRIMARY KEY AUTOINCREMENT,
            MeetingName TEXT NOT NULL,
            StartTime DATETIME NOT NULL,
            EndTime DATETIME NOT NULL,
            ScheduledBy INTEGER,
            IsActive INTEGER DEFAULT 1,
            CreatedBy INTEGER,
            CreatedOn DATETIME DEFAULT CURRENT_TIMESTAMP,
            ModifiedBy INTEGER,
            ModifiedOn DATETIME
        )
    """)

    # 2. Users Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Users (
            Idpk INTEGER PRIMARY KEY AUTOINCREMENT,
            Name TEXT NOT NULL,
            Email TEXT NOT NULL UNIQUE,
            IsActive INTEGER DEFAULT 1,
            CreatedBy INTEGER,
            CreatedOn DATETIME DEFAULT CURRENT_TIMESTAMP,
            ModifiedBy INTEGER,
            ModifiedOn DATETIME
        )
    """)

    # 3. Meeting User Mapping Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS MeetingUserMapping (
            Idpk INTEGER PRIMARY KEY AUTOINCREMENT,
            MeetingId INTEGER NOT NULL,
            UserId INTEGER NOT NULL,
            IsActive INTEGER DEFAULT 1,
            CreatedBy INTEGER,
            CreatedOn DATETIME DEFAULT CURRENT_TIMESTAMP,
            ModifiedBy INTEGER,
            ModifiedOn DATETIME,

            FOREIGN KEY (MeetingId)
                REFERENCES Meeting(Idpk),

            FOREIGN KEY (UserId)
                REFERENCES Users(Idpk),

            UNIQUE (MeetingId, UserId)
        )
    """)

    connection.commit()
    connection.close()

    print("Database and tables created successfully!")


if __name__ == "__main__":
    create_database()
