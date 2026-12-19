
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parent / "incident_registry.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH, timeout=30)
    connection.execute("PRAGMA journal_mode=WAL")
    return connection


def initialize_registry():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS incidents (
                incident_id TEXT PRIMARY KEY,
                service TEXT NOT NULL,
                status TEXT NOT NULL
                    CHECK(status IN ('pending', 'learned')),
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)


def reserve_incident(incident_id, service):
    initialize_registry()
    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        cursor = connection.execute("""
            INSERT OR IGNORE INTO incidents (
                incident_id, service, status, created_at, updated_at
            )
            VALUES (?, ?, 'pending', ?, ?)
        """, (incident_id, service, now, now))

        if cursor.rowcount == 1:
            return "reserved"

        existing = connection.execute("""
            SELECT status, service
            FROM incidents
            WHERE incident_id = ?
        """, (incident_id,)).fetchone()

        if existing is None:
            raise RuntimeError("Could not verify incident registry entry.")

        status, existing_service = existing

        if existing_service != service:
            raise ValueError(
                f"{incident_id} is already registered "
                f"under service '{existing_service}'."
            )

        return status


def mark_incident_learned(incident_id):
    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        cursor = connection.execute("""
            UPDATE incidents
            SET status = 'learned', updated_at = ?
            WHERE incident_id = ? AND status = 'pending'
        """, (now, incident_id))

        if cursor.rowcount != 1:
            raise RuntimeError(
                f"Could not mark {incident_id} as learned."
            )
def get_pending_incidents():
    initialize_registry()

    with get_connection() as connection:
        rows = connection.execute("""
            SELECT incident_id, service, created_at, updated_at
            FROM incidents
            WHERE status = 'pending'
            ORDER BY created_at
        """).fetchall()

    return [
        {
            "incident_id": row[0],
            "service": row[1],
            "created_at": row[2],
            "updated_at": row[3]
        }
        for row in rows
    ]
def get_all_incidents():
    initialize_registry()

    with get_connection() as connection:
        rows = connection.execute("""
            SELECT incident_id, service, status, created_at, updated_at
            FROM incidents
            ORDER BY created_at DESC
        """).fetchall()

    return [
        {
            "incident_id": row[0],
            "service": row[1],
            "status": row[2],
            "created_at": row[3],
            "updated_at": row[4]
        }
        for row in rows
    ]