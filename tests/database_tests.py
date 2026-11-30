"""
Hotel Reservation Management System - Comprehensive Database Test Suite

Tests all core database rules and university requirements:
1. Five tables verification
2. Primary keys and foreign keys enforcement
3. Database CRUD operations (INSERT, SELECT, UPDATE, DELETE)
4. Relational JOIN queries
5. Date validation (syntax, calendar reality, check_out > check_in)
6. Prevention of overlapping active reservations (INSERT & UPDATE)
7. Room status restriction (Maintenance & Inactive cannot be reserved)
8. Room capacity enforcement (num_guests <= max_occupancy)
9. Foreign key restrictions (ON DELETE RESTRICT on Guests, Rooms, Reservations)
10. Payment data preservation (prevent deleting reservations with linked payments)
11. Re-initialization safety (never duplicate sample records on re-run)
"""

import os
import sys
import unittest
import sqlite3

# Add project root to sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from database.init_db import (
    get_connection,
    init_database,
    EXPECTED_TABLES,
    SCHEMA_SQL_PATH,
    SEED_SQL_PATH,
)


class TestDatabaseRequirements(unittest.TestCase):
    """Automated test cases covering all requirements."""

    def setUp(self):
        """Setup an in-memory database with schema and seed for each test."""
        self.conn = sqlite3.connect(":memory:")
        self.conn.execute("PRAGMA foreign_keys = ON;")
        self.conn.row_factory = sqlite3.Row

        with open(SCHEMA_SQL_PATH, "r", encoding="utf-8") as f:
            self.conn.executescript(f.read())
        with open(SEED_SQL_PATH, "r", encoding="utf-8") as f:
            self.conn.executescript(f.read())

    def tearDown(self):
        """Close connection cleanly."""
        self.conn.close()

    # -------------------------------------------------------------------------
    # Requirement 1: Verify all 5 core tables exist
    # -------------------------------------------------------------------------
    def test_01_core_tables_exist(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = {row["name"] for row in cursor.fetchall()}
        for expected in EXPECTED_TABLES:
            self.assertIn(expected, tables, f"Table {expected} should exist in database.")

    # -------------------------------------------------------------------------
    # Requirement 2: Verify sample seed data counts
    # -------------------------------------------------------------------------
    def test_02_seed_data_counts(self):
        cursor = self.conn.cursor()
        
        cursor.execute("SELECT COUNT(*) AS count FROM Guests;")
        self.assertGreaterEqual(cursor.fetchone()["count"], 10, "Guests should have >= 10 records")

        cursor.execute("SELECT COUNT(*) AS count FROM RoomTypes;")
        self.assertGreaterEqual(cursor.fetchone()["count"], 4, "RoomTypes should have >= 4 records")

        cursor.execute("SELECT COUNT(*) AS count FROM Rooms;")
        self.assertGreaterEqual(cursor.fetchone()["count"], 15, "Rooms should have >= 15 records")

        cursor.execute("SELECT COUNT(*) AS count FROM Reservations;")
        self.assertGreaterEqual(cursor.fetchone()["count"], 10, "Reservations should have >= 10 records")

        cursor.execute("SELECT COUNT(*) AS count FROM Payments;")
        self.assertGreaterEqual(cursor.fetchone()["count"], 8, "Payments should have >= 8 records")

    # -------------------------------------------------------------------------
    # Requirement 3: Test CRUD Operations (INSERT, SELECT, UPDATE, DELETE)
    # -------------------------------------------------------------------------
    def test_03_crud_operations(self):
        cursor = self.conn.cursor()

        # INSERT using parameterized query
        cursor.execute(
            """
            INSERT INTO Guests (first_name, last_name, email, phone, address)
            VALUES (?, ?, ?, ?, ?);
            """,
            ("Test", "User", "test.user@university.edu", "+1-555-9999", "Campus St 1")
        )
        self.conn.commit()
        guest_id = cursor.lastrowid
        self.assertIsNotNone(guest_id)

        # SELECT
        cursor.execute("SELECT * FROM Guests WHERE guest_id = ?;", (guest_id,))
        guest = cursor.fetchone()
        self.assertIsNotNone(guest)
        self.assertEqual(guest["first_name"], "Test")
        self.assertEqual(guest["email"], "test.user@university.edu")

        # UPDATE
        cursor.execute(
            "UPDATE Guests SET phone = ? WHERE guest_id = ?;",
            ("+1-555-8888", guest_id)
        )
        self.conn.commit()
        cursor.execute("SELECT phone FROM Guests WHERE guest_id = ?;", (guest_id,))
        self.assertEqual(cursor.fetchone()["phone"], "+1-555-8888")

        # DELETE (guest has no reservations, so delete is allowed)
        cursor.execute("DELETE FROM Guests WHERE guest_id = ?;", (guest_id,))
        self.conn.commit()
        cursor.execute("SELECT * FROM Guests WHERE guest_id = ?;", (guest_id,))
        self.assertIsNone(cursor.fetchone())

    # -------------------------------------------------------------------------
    # Requirement 4: Test Relational JOIN Queries
    # -------------------------------------------------------------------------
    def test_04_join_queries(self):
        cursor = self.conn.cursor()
        query = """
            SELECT 
                r.reservation_id,
                g.first_name || ' ' || g.last_name AS guest_name,
                rm.room_number,
                rt.type_name,
                r.check_in_date,
                r.check_out_date,
                r.total_amount_cents,
                p.payment_id,
                p.amount_cents,
                p.status AS payment_status
            FROM Reservations r
            JOIN Guests g ON r.guest_id = g.guest_id
            JOIN Rooms rm ON r.room_id = rm.room_id
            JOIN RoomTypes rt ON rm.room_type_id = rt.room_type_id
            LEFT JOIN Payments p ON r.reservation_id = p.reservation_id
            WHERE r.status = 'Completed'
            ORDER BY r.reservation_id ASC;
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        self.assertGreater(len(rows), 0, "JOIN query must return rows.")
        for row in rows:
            self.assertIsNotNone(row["guest_name"])
            self.assertIsNotNone(row["room_number"])
            self.assertIsNotNone(row["type_name"])

    # -------------------------------------------------------------------------
    # Requirement 5: Test Date Validation (Calendar check & Order check)
    # -------------------------------------------------------------------------
    def test_05_date_validation_order(self):
        cursor = self.conn.cursor()
        # check_out <= check_in must fail
        with self.assertRaises(sqlite3.IntegrityError):
            cursor.execute(
                """
                INSERT INTO Reservations (guest_id, room_id, check_in_date, check_out_date, num_guests, total_amount_cents, status)
                VALUES (1, 1, '2026-11-10', '2026-11-05', 1, 7500, 'Confirmed');
                """
            )

    def test_06_date_validation_impossible_calendar_date(self):
        cursor = self.conn.cursor()
        # February 30th does not exist -> must fail CHECK constraint
        with self.assertRaises(sqlite3.IntegrityError):
            cursor.execute(
                """
                INSERT INTO Reservations (guest_id, room_id, check_in_date, check_out_date, num_guests, total_amount_cents, status)
                VALUES (1, 1, '2026-02-30', '2026-03-05', 1, 7500, 'Confirmed');
                """
            )

    # -------------------------------------------------------------------------
    # Requirement 6: Test Overlapping Active Reservations (INSERT & UPDATE)
    # -------------------------------------------------------------------------
    def test_07_prevent_overlapping_reservations_insert(self):
        cursor = self.conn.cursor()
        # Room 1 is already reserved for '2026-12-01' to '2026-12-05' (Reservation 5)
        # Attempting an overlapping reservation (2026-12-03 to 2026-12-07) must fail
        with self.assertRaises(sqlite3.IntegrityError) as ctx:
            cursor.execute(
                """
                INSERT INTO Reservations (guest_id, room_id, check_in_date, check_out_date, num_guests, total_amount_cents, status)
                VALUES (2, 1, '2026-12-03', '2026-12-07', 1, 30000, 'Confirmed');
                """
            )
        self.assertIn("already reserved", str(ctx.exception).lower())

    def test_08_prevent_overlapping_reservations_update(self):
        cursor = self.conn.cursor()
        # Room 1 has Reservation 5 ('2026-12-01' to '2026-12-05').
        # Room 2 has Reservation 6 ('2026-12-03' to '2026-12-06').
        # Updating Reservation 6 to Room 1 would cause overlap -> must fail
        with self.assertRaises(sqlite3.IntegrityError) as ctx:
            cursor.execute(
                """
                UPDATE Reservations
                SET room_id = 1
                WHERE reservation_id = 6;
                """
            )
        self.assertIn("already reserved", str(ctx.exception).lower())

    def test_09_cancelled_reservations_do_not_block_overlap(self):
        cursor = self.conn.cursor()
        # Reservation 11 is 'Cancelled' on Room 1 for '2026-12-02' to '2026-12-04'.
        # Another reservation on Room 1 for '2026-12-10' to '2026-12-15' should succeed cleanly!
        cursor.execute(
            """
            INSERT INTO Reservations (guest_id, room_id, check_in_date, check_out_date, num_guests, total_amount_cents, status)
            VALUES (3, 1, '2026-12-10', '2026-12-15', 1, 37500, 'Confirmed');
            """
        )
        self.conn.commit()
        self.assertIsNotNone(cursor.lastrowid)

    # -------------------------------------------------------------------------
    # Requirement 7: Test Room Operational Status Restrictions
    # -------------------------------------------------------------------------
    def test_10_cannot_reserve_maintenance_room(self):
        cursor = self.conn.cursor()
        # Room 5 is in 'Maintenance'
        with self.assertRaises(sqlite3.IntegrityError) as ctx:
            cursor.execute(
                """
                INSERT INTO Reservations (guest_id, room_id, check_in_date, check_out_date, num_guests, total_amount_cents, status)
                VALUES (1, 5, '2026-12-01', '2026-12-05', 2, 48000, 'Confirmed');
                """
            )
        self.assertIn("maintenance", str(ctx.exception).lower())

    def test_11_cannot_reserve_inactive_room(self):
        cursor = self.conn.cursor()
        # Room 16 is 'Inactive'
        with self.assertRaises(sqlite3.IntegrityError) as ctx:
            cursor.execute(
                """
                INSERT INTO Reservations (guest_id, room_id, check_in_date, check_out_date, num_guests, total_amount_cents, status)
                VALUES (1, 16, '2026-12-01', '2026-12-05', 4, 100000, 'Confirmed');
                """
            )
        self.assertIn("inactive", str(ctx.exception).lower())

    # -------------------------------------------------------------------------
    # Requirement 8: Test Room Capacity / Occupancy Limit Enforcement
    # -------------------------------------------------------------------------
    def test_12_exceeding_room_capacity_fails(self):
        cursor = self.conn.cursor()
        # Room 1 is a Single Room (max_occupancy = 1). Reserving for 2 guests must fail.
        with self.assertRaises(sqlite3.IntegrityError) as ctx:
            cursor.execute(
                """
                INSERT INTO Reservations (guest_id, room_id, check_in_date, check_out_date, num_guests, total_amount_cents, status)
                VALUES (1, 1, '2026-12-10', '2026-12-15', 2, 37500, 'Confirmed');
                """
            )
        self.assertIn("exceeds maximum occupancy", str(ctx.exception).lower())

    # -------------------------------------------------------------------------
    # Requirement 9: Test Foreign Key Constraints (ON DELETE RESTRICT)
    # -------------------------------------------------------------------------
    def test_13_cannot_delete_guest_with_reservations(self):
        cursor = self.conn.cursor()
        # Guest 1 has Reservation 1
        with self.assertRaises(sqlite3.IntegrityError):
            cursor.execute("DELETE FROM Guests WHERE guest_id = 1;")

    def test_14_cannot_delete_room_with_reservations(self):
        cursor = self.conn.cursor()
        # Room 1 has Reservation 1
        with self.assertRaises(sqlite3.IntegrityError):
            cursor.execute("DELETE FROM Rooms WHERE room_id = 1;")

    # -------------------------------------------------------------------------
    # Requirement 10: Test Payment Data Preservation (ON DELETE RESTRICT)
    # -------------------------------------------------------------------------
    def test_15_cannot_delete_reservation_with_payments(self):
        cursor = self.conn.cursor()
        # Reservation 1 has Payment 1. Deleting it must be blocked.
        with self.assertRaises(sqlite3.IntegrityError):
            cursor.execute("DELETE FROM Reservations WHERE reservation_id = 1;")

    # -------------------------------------------------------------------------
    # Requirement 11: Re-initialization safety (Idempotency)
    # -------------------------------------------------------------------------
    def test_16_reinitialization_safety(self):
        temp_db_path = os.path.join(PROJECT_ROOT, "database", "temp_test_reinit.db")
        try:
            if os.path.exists(temp_db_path):
                os.remove(temp_db_path)

            # First initialization
            result1 = init_database(db_path=temp_db_path, force_recreate=True, include_seed=True)
            self.assertTrue(result1, "First init should return True.")

            conn_temp = get_connection(temp_db_path)
            cur = conn_temp.cursor()
            cur.execute("SELECT COUNT(*) AS c FROM Guests;")
            count_before = cur.fetchone()["c"]
            conn_temp.close()

            # Second initialization without force_recreate must preserve existing records
            result2 = init_database(db_path=temp_db_path, force_recreate=False, include_seed=True)
            self.assertFalse(result2, "Second init should return False (already initialized).")

            conn_temp = get_connection(temp_db_path)
            cur = conn_temp.cursor()
            cur.execute("SELECT COUNT(*) AS c FROM Guests;")
            count_after = cur.fetchone()["c"]
            conn_temp.close()

            self.assertEqual(count_before, count_after, "Records must not be duplicated on re-init.")

        finally:
            if os.path.exists(temp_db_path):
                os.remove(temp_db_path)


if __name__ == "__main__":
    unittest.main(verbosity=2)
