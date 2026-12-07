import sqlite3
from pathlib import Path

DB_FILE = Path(__file__).resolve().parent.parent / "smart_city.db"

def connect():
    connection = sqlite3.connect(DB_FILE)
    connection.row_factory = sqlite3.Row
    return connection

def init_db():
    with connect() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_type TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT NOT NULL,
            severity TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'Received',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """)

def create_report(report_type, category, description, severity, latitude, longitude):
    with connect() as conn:
        cursor = conn.execute("""
        INSERT INTO reports
        (report_type, category, description, severity, latitude, longitude)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (report_type, category, description, severity, latitude, longitude))
        return cursor.lastrowid

def get_reports():
    with connect() as conn:
        rows = conn.execute("SELECT * FROM reports ORDER BY id DESC").fetchall()
        return [dict(row) for row in rows]
