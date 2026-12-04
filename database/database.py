
import sqlite3

DATABASE_NAME = "calendar_schedular_agent.db"

def get_db_connection():
    connection = sqlite3.connect(DATABASE_NAME)

    # Return query results as dictionaries
    connection.row_factory = sqlite3.Row

    return connection
