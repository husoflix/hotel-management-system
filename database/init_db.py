"""
Hotel Reservation Management System
Database Initialization & Connection Management Module
"""

import os
import sqlite3
from typing import Optional

# Base directory for database files
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BASE_DIR)

DEFAULT_DB_PATH = os.path.join(BASE_DIR, "hotel.db")
SCHEMA_SQL_PATH = os.path.join(BASE_DIR, "schema.sql")
SEED_SQL_PATH = os.path.join(BASE_DIR, "seed.sql")

EXPECTED_TABLES = ("Guests", "RoomTypes", "Rooms", "Reservations", "Payments")


def get_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    """
    Establishes and returns an SQLite database connection with:
    - Foreign key enforcement enabled (PRAGMA foreign_keys = ON)
    - Row factory configured to sqlite3.Row for convenient column access
    """
    target_path = db_path if db_path is not None else DEFAULT_DB_PATH
    conn = sqlite3.connect(target_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.row_factory = sqlite3.Row
    return conn


def is_database_initialized(conn: sqlite3.Connection) -> bool:
    """
    Checks if all required core tables already exist in the database.
    """
    cursor = conn.cursor()
    placeholders = ",".join("?" for _ in EXPECTED_TABLES)
    query = f"""
        SELECT COUNT(name) AS table_count
        FROM sqlite_master
        WHERE type = 'table' AND name IN ({placeholders});
    """
    cursor.execute(query, EXPECTED_TABLES)
    row = cursor.fetchone()
    return bool(row and row["table_count"] == len(EXPECTED_TABLES))


def init_database(
    db_path: Optional[str] = None,
    force_recreate: bool = False,
    include_seed: bool = True,
) -> bool:
    """
    Initializes the database:
    - Creates tables, constraints, indexes, and triggers from schema.sql.
    - Seeds initial sample data from seed.sql only on first run.
    - If already initialized and force_recreate=False, does NOT overwrite data.
    - Uses transactions: all steps commit atomically or roll back on error.

    Returns:
        True if freshly initialized, False if already initialized and preserved.
    """
    target_path = db_path if db_path is not None else DEFAULT_DB_PATH

    # If force recreation requested, remove the existing file
    if force_recreate and target_path != ":memory:" and os.path.exists(target_path):
        os.remove(target_path)

    conn = get_connection(target_path)
    try:
        # Check if already initialized
        if not force_recreate and is_database_initialized(conn):
            print(f"[INFO] Database already initialized at: {target_path}. Existing records preserved.")
            return False

        # Read schema and seed files
        with open(SCHEMA_SQL_PATH, "r", encoding="utf-8") as f:
            schema_script = f.read()

        # Execute schema inside an atomic transaction
        with conn:
            conn.executescript(schema_script)

        # Seed data if requested and available
        if include_seed and os.path.exists(SEED_SQL_PATH):
            with open(SEED_SQL_PATH, "r", encoding="utf-8") as f:
                seed_script = f.read()
            with conn:
                conn.executescript(seed_script)

        print(f"[SUCCESS] Database successfully initialized and seeded at: {target_path}")
        return True

    except sqlite3.Error as exc:
        print(f"[ERROR] Database initialization failed: {exc}")
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    init_database()
