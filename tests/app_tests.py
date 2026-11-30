"""
Hotel Reservation Management System - Application Layer Test Suite

Tests high-level services and business operations in an isolated test environment:
- Guest CRUD operations & validation
- Room CRUD operations & operational status
- Room type CRUD operations
- Available room search with dynamic filtering & night calculations
- Reservation creation, capacity checks, date order, and overlap prevention
- Reservation cancellation & room re-availability
- Payment processing, partial payments, overpayment prevention, and balance tracking
- Statistical reporting & aggregation calculations
"""

import os
import sys
import unittest
import sqlite3

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from database.init_db import SCHEMA_SQL_PATH, SEED_SQL_PATH
from src.repository import HotelRepository
from src.services import (
    HotelService,
    format_cents_to_currency,
    parse_currency_to_cents,
    validate_iso_date,
    validate_date_range,
)


class TestHotelApplication(unittest.TestCase):
    """Test suite for business services and application operations."""

    def setUp(self):
        """Create a fresh in-memory database with schema and seed data for each test."""
        self.conn = sqlite3.connect(":memory:")
        self.conn.execute("PRAGMA foreign_keys = ON;")
        self.conn.row_factory = sqlite3.Row

        with open(SCHEMA_SQL_PATH, "r", encoding="utf-8") as f:
            self.conn.executescript(f.read())
        with open(SEED_SQL_PATH, "r", encoding="utf-8") as f:
            self.conn.executescript(f.read())

        self.repo = HotelRepository(self.conn)
        self.service = HotelService(self.repo)

    def tearDown(self):
        self.conn.close()

    # -------------------------------------------------------------------------
    # 1. GUEST MANAGEMENT TESTS
    # -------------------------------------------------------------------------

    def test_01_guest_registration_and_search(self):
        # Register new guest
        guest_id = self.service.register_guest(
            first_name="Thomas",
            last_name="Anderson",
            email="neo@matrix.org",
            phone="+1-555-0999",
            address="Nebuchadnezzar Deck 3"
        )
        self.assertGreater(guest_id, 0)

        # Search by email
        results = self.service.search_guests("neo@matrix.org")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["first_name"], "Thomas")

        # Duplicate email should fail
        with self.assertRaises(ValueError):
            self.service.register_guest("Thomas", "Anderson", "neo@matrix.org", "+1-555-0999")

    def test_02_guest_update_and_delete(self):
        guest_id = self.service.register_guest(
            first_name="Temporary",
            last_name="Guest",
            email="temp.guest@example.com",
            phone="+1-555-0000"
        )
        # Update
        updated = self.service.update_guest(
            guest_id=guest_id,
            first_name="Permanent",
            last_name="Guest",
            email="perm.guest@example.com",
            phone="+1-555-0001",
            address="New Address"
        )
        self.assertTrue(updated)
        g = self.service.get_guest(guest_id)
        self.assertEqual(g["first_name"], "Permanent")
        self.assertEqual(g["email"], "perm.guest@example.com")

        # Delete (no dependent reservations)
        deleted = self.service.delete_guest(guest_id)
        self.assertTrue(deleted)
        with self.assertRaises(ValueError):
            self.service.get_guest(guest_id)

    def test_03_cannot_delete_guest_with_reservations(self):
        # Guest 1 has reservations in seed data
        with self.assertRaises(ValueError) as ctx:
            self.service.delete_guest(1)
        self.assertIn("reservation history", str(ctx.exception).lower())

    # -------------------------------------------------------------------------
    # 2. ROOM TYPE MANAGEMENT TESTS
    # -------------------------------------------------------------------------

    def test_04_room_type_crud(self):
        # Add new type
        rt_id = self.service.register_room_type(
            type_name="Presidential Penthouse",
            description="Top floor penthouse with private terrace",
            base_price_cents=50000,
            max_occupancy=6
        )
        self.assertGreater(rt_id, 0)

        # Update
        self.service.update_room_type(
            room_type_id=rt_id,
            type_name="Presidential Penthouse Suite",
            description="Updated luxury penthouse",
            base_price_cents=60000,
            max_occupancy=6
        )
        rt = self.service.get_room_type(rt_id)
        self.assertEqual(rt["type_name"], "Presidential Penthouse Suite")
        self.assertEqual(rt["base_price_per_night_cents"], 60000)

        # Delete (unused)
        deleted = self.service.delete_room_type(rt_id)
        self.assertTrue(deleted)

    def test_05_cannot_delete_used_room_type(self):
        # RoomType 1 has rooms assigned to it
        with self.assertRaises(ValueError) as ctx:
            self.service.delete_room_type(1)
        self.assertIn("rooms are assigned", str(ctx.exception).lower())

    # -------------------------------------------------------------------------
    # 3. ROOM MANAGEMENT TESTS
    # -------------------------------------------------------------------------

    def test_06_room_crud_and_status(self):
        # Add room
        room_id = self.service.register_room(
            room_number="999",
            room_type_id=1,
            floor=9,
            status="Available"
        )
        self.assertGreater(room_id, 0)

        # Change status to Maintenance
        self.service.change_room_status(room_id, "Maintenance")
        r = self.service.get_room(room_id)
        self.assertEqual(r["status"], "Maintenance")

        # Delete (no reservations)
        deleted = self.service.delete_room(room_id)
        self.assertTrue(deleted)

    def test_07_cannot_delete_room_with_reservations(self):
        # Room 1 has reservations in seed data
        with self.assertRaises(ValueError) as ctx:
            self.service.delete_room(1)
        self.assertIn("reservations reference this room", str(ctx.exception).lower())

    # -------------------------------------------------------------------------
    # 4. AVAILABLE ROOM SEARCH TESTS
    # -------------------------------------------------------------------------

    def test_08_search_available_rooms_excludes_booked_and_maintenance(self):
        # Check-in: 2026-12-01, Check-out: 2026-12-05 (4 nights)
        # Room 1 (101) has Reservation 5 on these dates -> should NOT appear.
        # Room 2 (102) has Reservation 6 (2026-12-03 to 2026-12-06) -> should NOT appear.
        # Room 5 (105) is in 'Maintenance' -> should NOT appear.
        # Room 16 (306) is 'Inactive' -> should NOT appear.
        results = self.service.search_available_rooms("2026-12-01", "2026-12-05", num_guests=1)
        available_room_numbers = {r["room_number"] for r in results}

        self.assertNotIn("101", available_room_numbers, "Booked room 101 must not be available.")
        self.assertNotIn("102", available_room_numbers, "Booked room 102 must not be available.")
        self.assertNotIn("105", available_room_numbers, "Maintenance room 105 must not be available.")
        self.assertNotIn("306", available_room_numbers, "Inactive room 306 must not be available.")
        self.assertIn("103", available_room_numbers, "Unbooked room 103 should be available.")

        # Check total stay calculation: Room 103 is Single (7500 cents * 4 nights = 30000 cents)
        room_103 = next(r for r in results if r["room_number"] == "103")
        self.assertEqual(room_103["nights"], 4)
        self.assertEqual(room_103["stay_total_cents"], 30000)

    # -------------------------------------------------------------------------
    # 5. RESERVATION CREATION & VALIDATION TESTS
    # -------------------------------------------------------------------------

    def test_09_create_reservation_success(self):
        res = self.service.create_reservation(
            guest_id=1,
            room_id=2,  # Room 102 (Single Room, 7500 cents)
            check_in_str="2026-12-10",
            check_out_str="2026-12-13",  # 3 nights
            num_guests=1,
            special_requests="Corner room"
        )
        self.assertGreater(res["reservation_id"], 0)
        self.assertEqual(res["nights"], 3)
        self.assertEqual(res["total_amount_cents"], 22500)
        self.assertEqual(res["status"], "Confirmed")

    def test_10_reservation_fails_on_overlapping_dates(self):
        # Room 1 has Reservation 5: 2026-12-01 to 2026-12-05
        with self.assertRaises(ValueError) as ctx:
            self.service.create_reservation(
                guest_id=2,
                room_id=1,
                check_in_str="2026-12-03",
                check_out_str="2026-12-07",
                num_guests=1
            )
        self.assertIn("already reserved", str(ctx.exception).lower())

    def test_11_reservation_fails_on_capacity_exceeded(self):
        # Room 1 is Single Room (max_occupancy = 1)
        with self.assertRaises(ValueError) as ctx:
            self.service.create_reservation(
                guest_id=1,
                room_id=1,
                check_in_str="2026-12-10",
                check_out_str="2026-12-12",
                num_guests=2  # Exceeds max 1
            )
        self.assertIn("capacity", str(ctx.exception).lower())

    def test_12_reservation_fails_on_maintenance_room(self):
        # Room 5 is in Maintenance
        with self.assertRaises(ValueError) as ctx:
            self.service.create_reservation(
                guest_id=1,
                room_id=5,
                check_in_str="2026-12-10",
                check_out_str="2026-12-12",
                num_guests=1
            )
        self.assertIn("maintenance", str(ctx.exception).lower())

    # -------------------------------------------------------------------------
    # 6. RESERVATION CANCELLATION & DETAILS TESTS
    # -------------------------------------------------------------------------

    def test_13_reservation_cancellation_frees_room(self):
        # Cancel Reservation 5 (Room 1, 2026-12-01 to 2026-12-05)
        cancel_info = self.service.cancel_reservation(5)
        self.assertTrue(cancel_info["cancelled"])

        # Verifying details reflect cancelled status
        details = self.service.get_reservation_details(5)
        self.assertEqual(details["status"], "Cancelled")

        # Now Room 1 should be bookable on those exact dates!
        new_res = self.service.create_reservation(
            guest_id=3,
            room_id=1,
            check_in_str="2026-12-01",
            check_out_str="2026-12-05",
            num_guests=1
        )
        self.assertGreater(new_res["reservation_id"], 0)

    # -------------------------------------------------------------------------
    # 7. PAYMENT MANAGEMENT TESTS
    # -------------------------------------------------------------------------

    def test_14_payment_processing_partial_and_full(self):
        # Reservation 10 has total $1,250.00 (125000 cents) and a pending deposit of 50000 cents in seed data
        details = self.service.get_reservation_details(10)
        self.assertEqual(details["total_amount_cents"], 125000)

        # Make a partial payment of $500.00 (50000 cents)
        pid1 = self.service.process_payment(
            reservation_id=10,
            amount_cents=50000,
            payment_method="Credit Card"
        )
        self.assertGreater(pid1, 0)

        # Outstanding balance should now be 125000 - 50000 = 75000 cents
        d2 = self.service.get_reservation_details(10)
        self.assertEqual(d2["balance_due_cents"], 75000)

        # Pay remaining balance of $750.00 (75000 cents)
        pid2 = self.service.process_payment(
            reservation_id=10,
            amount_cents=75000,
            payment_method="Bank Transfer"
        )
        self.assertGreater(pid2, 0)

        # Outstanding balance should now be $0.00
        d3 = self.service.get_reservation_details(10)
        self.assertEqual(d3["balance_due_cents"], 0)

    def test_15_prevent_overpayment(self):
        # Reservation 7 total: 60000 cents, paid: 60000 cents (balance: 0)
        with self.assertRaises(ValueError) as ctx:
            self.service.process_payment(
                reservation_id=7,
                amount_cents=1000,
                payment_method="Cash"
            )
        self.assertIn("fully paid", str(ctx.exception).lower())

    # -------------------------------------------------------------------------
    # 8. REPORTS & STATISTICS TESTS
    # -------------------------------------------------------------------------

    def test_16_reports_and_metrics(self):
        reports = self.service.get_reports()
        gen = reports["general"]

        self.assertGreaterEqual(gen["total_guests"], 12)
        self.assertGreaterEqual(gen["total_rooms"], 16)
        self.assertGreaterEqual(gen["available_rooms"], 14)
        self.assertEqual(gen["maintenance_rooms"], 1)
        self.assertEqual(gen["inactive_rooms"], 1)
        self.assertGreaterEqual(gen["total_reservations"], 11)
        self.assertGreater(gen["total_paid_cents"], 0)

        room_types = reports["room_types"]
        self.assertEqual(len(room_types), 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
