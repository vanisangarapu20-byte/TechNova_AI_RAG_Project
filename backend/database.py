
import sqlite3
from backend.config import SQLITE_PATH


def get_connection():
    SQLITE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(
        SQLITE_PATH,
        timeout=30
    )

    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():
    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS ticket_requests (
                request_id INTEGER PRIMARY KEY AUTOINCREMENT,
                incident_id TEXT NOT NULL,
                requested_by TEXT NOT NULL,
                short_description TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'PENDING_APPROVAL',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()


def create_ticket_request(
    incident_id: str,
    requested_by: str,
    short_description: str
):

    with get_connection() as conn:

        cursor = conn.execute(
            """
            INSERT INTO ticket_requests
            (incident_id, requested_by, short_description)
            VALUES (?, ?, ?)
            """,
            (incident_id, requested_by, short_description),
        )

        conn.commit()

        return {
            "request_id": cursor.lastrowid,
            "status": "PENDING_APPROVAL"
        }


def list_ticket_requests():

    with get_connection() as conn:

        rows = conn.execute(
            """
            SELECT *
            FROM ticket_requests
            ORDER BY request_id DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]
