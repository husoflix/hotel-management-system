"""
Database Connection and Initialization Module (SQLite3)
Term Project - Part 1
"""

import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "hotel.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")
SEED_PATH = os.path.join(BASE_DIR, "seed.sql")

REQUIRED_TABLES = ("Guests", "RoomTypes", "Rooms", "Reservations", "Payments")


def get_connection() -> sqlite3.Connection:
    """Establishes an SQLite connection with foreign key constraints enabled."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_database() -> None:
    """Creates tables and inserts sample data if the database is not initialized yet."""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT COUNT(name) FROM sqlite_master WHERE type = 'table' AND name IN (?, ?, ?, ?, ?);",
            REQUIRED_TABLES,
        )
        existing_count = cursor.fetchone()[0]

        if existing_count == len(REQUIRED_TABLES):
            return

        with open(SCHEMA_PATH, "r", encoding="utf-8") as schema_file:
            conn.executescript(schema_file.read())

        with open(SEED_PATH, "r", encoding="utf-8") as seed_file:
            conn.executescript(seed_file.read())

        conn.commit()
        print(f"[INFO] Database created and populated with sample data: {DB_PATH}")
    except (sqlite3.Error, OSError) as err:
        if conn:
            conn.rollback()
        print(f"[ERROR] Failed to initialize database: {err}")
        raise
    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    init_database()
