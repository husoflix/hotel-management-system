#!/usr/bin/env python3
"""
Hotel Reservation Management System
Main Application Entry Point (Part 1 - Console Application)
"""

import sys
import os

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from database.init_db import init_database, get_connection
from src.repository import HotelRepository
from src.services import HotelService
from src.cli import HotelCLI


def main():
    """Initializes database if needed and starts the console application."""
    print("Initializing Hotel Reservation Management System...")

    # Ensure database is initialized (idempotent; preserves existing records)
    init_database()

    # Create connection, repository, service, and launch CLI
    conn = get_connection()
    try:
        repo = HotelRepository(conn)
        service = HotelService(repo)
        cli = HotelCLI(service)
        cli.run()
    except KeyboardInterrupt:
        print("\n\nApplication interrupted. Exiting safely...")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
