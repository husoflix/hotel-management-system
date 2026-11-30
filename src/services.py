"""
Hotel Reservation Management System
Service Layer: Implements business logic, validations, calculations, and error translation.
"""

from datetime import date, datetime
from typing import List, Dict, Any, Optional, Tuple
import sqlite3
import re

from src.repository import HotelRepository


# -----------------------------------------------------------------------------
# Utility Functions
# -----------------------------------------------------------------------------

def format_cents_to_currency(cents: int, symbol: str = "$") -> str:
    """Formats an integer cent value into a standard currency string (e.g. 12500 -> '$125.00')."""
    negative = cents < 0
    abs_cents = abs(cents)
    dollars = abs_cents // 100
    remainder = abs_cents % 100
    prefix = "-" if negative else ""
    return f"{prefix}{symbol}{dollars:,}.{remainder:02d}"


def parse_currency_to_cents(amount_str: str) -> int:
    """Parses user input like '120', '120.5', '$120.50' into integer cents."""
    cleaned = amount_str.strip().replace("$", "").replace(",", "")
    try:
        val = float(cleaned)
        if val <= 0:
            raise ValueError("Amount must be greater than zero.")
        return int(round(val * 100))
    except ValueError as exc:
        raise ValueError(f"Invalid monetary value '{amount_str}'. Please enter a positive amount like 120.00.") from exc


def validate_iso_date(date_str: str, field_name: str = "Date") -> date:
    """Parses and verifies valid ISO calendar date format YYYY-MM-DD."""
    cleaned = date_str.strip()
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", cleaned):
        raise ValueError(f"{field_name} must be in YYYY-MM-DD format (e.g. 2026-12-01).")
    try:
        parsed = date.fromisoformat(cleaned)
        return parsed
    except ValueError as exc:
        raise ValueError(f"Invalid calendar date for {field_name}: '{cleaned}' is not a real calendar date.") from exc


def validate_date_range(check_in_str: str, check_out_str: str) -> Tuple[date, date, int]:
    """Validates check-in and check-out dates and calculates number of nights."""
    check_in = validate_iso_date(check_in_str, "Check-in date")
    check_out = validate_iso_date(check_out_str, "Check-out date")

    if check_out <= check_in:
        raise ValueError(f"Check-out date ({check_out}) must be strictly later than check-in date ({check_in}).")

    nights = (check_out - check_in).days
    return check_in, check_out, nights


# -----------------------------------------------------------------------------
# Hotel Service
# -----------------------------------------------------------------------------

class HotelService:
    """Business logic coordinator between user interface and repository."""

    def __init__(self, repo: HotelRepository):
        self.repo = repo

    # =========================================================================
    # GUESTS
    # =========================================================================

    def register_guest(self, first_name: str, last_name: str, email: str, phone: str, address: Optional[str] = None) -> int:
        if not first_name.strip() or not last_name.strip():
            raise ValueError("Guest first and last name cannot be empty.")
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email.strip()):
            raise ValueError("Invalid email address format (e.g. user@example.com).")
        if len(phone.strip()) < 7:
            raise ValueError("Phone number must contain at least 7 characters.")

        try:
            return self.repo.add_guest(first_name, last_name, email, phone, address)
        except sqlite3.IntegrityError as exc:
            if "UNIQUE constraint failed: Guests.email" in str(exc):
                raise ValueError(f"A guest with email '{email.strip()}' already exists.") from exc
            raise ValueError(f"Database error registering guest: {exc}") from exc

    def list_all_guests(self) -> List[sqlite3.Row]:
        return self.repo.get_all_guests()

    def search_guests(self, term: str) -> List[sqlite3.Row]:
        if not term.strip():
            return self.repo.get_all_guests()
        return self.repo.search_guests(term)

    def get_guest(self, guest_id: int) -> sqlite3.Row:
        guest = self.repo.get_guest_by_id(guest_id)
        if not guest:
            raise ValueError(f"Guest with ID #{guest_id} not found.")
        return guest

    def update_guest(self, guest_id: int, first_name: str, last_name: str, email: str, phone: str, address: Optional[str]) -> bool:
        self.get_guest(guest_id)  # Validate existence
        if not first_name.strip() or not last_name.strip():
            raise ValueError("Guest first and last name cannot be empty.")
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email.strip()):
            raise ValueError("Invalid email address format.")
        if len(phone.strip()) < 7:
            raise ValueError("Phone number must contain at least 7 characters.")

        try:
            return self.repo.update_guest(guest_id, first_name, last_name, email, phone, address)
        except sqlite3.IntegrityError as exc:
            if "UNIQUE constraint failed: Guests.email" in str(exc):
                raise ValueError(f"A guest with email '{email.strip()}' already exists.") from exc
            raise ValueError(f"Error updating guest: {exc}") from exc

    def delete_guest(self, guest_id: int) -> bool:
        self.get_guest(guest_id)
        try:
            return self.repo.delete_guest(guest_id)
        except sqlite3.IntegrityError as exc:
            raise ValueError(
                f"Cannot delete guest #{guest_id}: This guest has reservation history. (Foreign key restriction)"
            ) from exc

    # =========================================================================
    # ROOM TYPES
    # =========================================================================

    def register_room_type(self, type_name: str, description: Optional[str], base_price_cents: int, max_occupancy: int) -> int:
        if not type_name.strip():
            raise ValueError("Room type name cannot be empty.")
        if base_price_cents <= 0:
            raise ValueError("Base price per night must be greater than zero.")
        if max_occupancy < 1:
            raise ValueError("Maximum occupancy must be at least 1 guest.")

        try:
            return self.repo.add_room_type(type_name, description, base_price_cents, max_occupancy)
        except sqlite3.IntegrityError as exc:
            if "UNIQUE constraint failed: RoomTypes.type_name" in str(exc):
                raise ValueError(f"Room type '{type_name.strip()}' already exists.") from exc
            raise ValueError(f"Error adding room type: {exc}") from exc

    def list_all_room_types(self) -> List[sqlite3.Row]:
        return self.repo.get_all_room_types()

    def get_room_type(self, room_type_id: int) -> sqlite3.Row:
        rt = self.repo.get_room_type_by_id(room_type_id)
        if not rt:
            raise ValueError(f"Room type with ID #{room_type_id} not found.")
        return rt

    def update_room_type(self, room_type_id: int, type_name: str, description: Optional[str], base_price_cents: int, max_occupancy: int) -> bool:
        self.get_room_type(room_type_id)
        if not type_name.strip():
            raise ValueError("Room type name cannot be empty.")
        if base_price_cents <= 0:
            raise ValueError("Base price per night must be greater than zero.")
        if max_occupancy < 1:
            raise ValueError("Maximum occupancy must be at least 1 guest.")

        try:
            return self.repo.update_room_type(room_type_id, type_name, description, base_price_cents, max_occupancy)
        except sqlite3.IntegrityError as exc:
            if "UNIQUE constraint failed: RoomTypes.type_name" in str(exc):
                raise ValueError(f"Room type '{type_name.strip()}' already exists.") from exc
            raise ValueError(f"Error updating room type: {exc}") from exc

    def delete_room_type(self, room_type_id: int) -> bool:
        self.get_room_type(room_type_id)
        try:
            return self.repo.delete_room_type(room_type_id)
        except sqlite3.IntegrityError as exc:
            raise ValueError(
                f"Cannot delete room type #{room_type_id}: Existing rooms are assigned to this type. (Foreign key restriction)"
            ) from exc

    # =========================================================================
    # ROOMS
    # =========================================================================

    def register_room(self, room_number: str, room_type_id: int, floor: int, status: str = "Available") -> int:
        if not room_number.strip():
            raise ValueError("Room number cannot be empty.")
        if floor < 0:
            raise ValueError("Floor cannot be negative.")
        if status not in ("Available", "Maintenance", "Inactive"):
            raise ValueError("Room status must be 'Available', 'Maintenance', or 'Inactive'.")

        self.get_room_type(room_type_id)  # Validate type existence

        try:
            return self.repo.add_room(room_number, room_type_id, floor, status)
        except sqlite3.IntegrityError as exc:
            if "UNIQUE constraint failed: Rooms.room_number" in str(exc):
                raise ValueError(f"Room number '{room_number.strip()}' already exists.") from exc
            raise ValueError(f"Error adding room: {exc}") from exc

    def list_all_rooms(self) -> List[sqlite3.Row]:
        return self.repo.get_all_rooms()

    def search_rooms(self, term: str) -> List[sqlite3.Row]:
        if not term.strip():
            return self.repo.get_all_rooms()
        return self.repo.search_rooms(term)

    def get_room(self, room_id: int) -> sqlite3.Row:
        room = self.repo.get_room_by_id(room_id)
        if not room:
            raise ValueError(f"Room with ID #{room_id} not found.")
        return room

    def update_room(self, room_id: int, room_number: str, room_type_id: int, floor: int, status: str) -> bool:
        self.get_room(room_id)
        self.get_room_type(room_type_id)
        if not room_number.strip():
            raise ValueError("Room number cannot be empty.")
        if floor < 0:
            raise ValueError("Floor cannot be negative.")
        if status not in ("Available", "Maintenance", "Inactive"):
            raise ValueError("Room status must be 'Available', 'Maintenance', or 'Inactive'.")

        try:
            return self.repo.update_room(room_id, room_number, room_type_id, floor, status)
        except sqlite3.IntegrityError as exc:
            if "UNIQUE constraint failed: Rooms.room_number" in str(exc):
                raise ValueError(f"Room number '{room_number.strip()}' already exists.") from exc
            raise ValueError(f"Error updating room: {exc}") from exc

    def change_room_status(self, room_id: int, new_status: str) -> bool:
        self.get_room(room_id)
        if new_status not in ("Available", "Maintenance", "Inactive"):
            raise ValueError("Status must be 'Available', 'Maintenance', or 'Inactive'.")
        return self.repo.update_room_status(room_id, new_status)

    def delete_room(self, room_id: int) -> bool:
        self.get_room(room_id)
        try:
            return self.repo.delete_room(room_id)
        except sqlite3.IntegrityError as exc:
            raise ValueError(
                f"Cannot delete room #{room_id}: Historical or active reservations reference this room. (Foreign key restriction)"
            ) from exc

    # =========================================================================
    # AVAILABLE ROOM SEARCH
    # =========================================================================

    def search_available_rooms(self, check_in_str: str, check_out_str: str, num_guests: int,
                               room_type_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Calculates availability for given date range and returns enriched room records with total price.
        """
        check_in, check_out, nights = validate_date_range(check_in_str, check_out_str)
        if num_guests < 1:
            raise ValueError("Number of guests must be at least 1.")

        if room_type_id is not None:
            self.get_room_type(room_type_id)

        rows = self.repo.find_available_rooms(str(check_in), str(check_out), num_guests, room_type_id)

        results = []
        for r in rows:
            rate_cents = r["base_price_per_night_cents"]
            stay_total_cents = rate_cents * nights
            results.append({
                "room_id": r["room_id"],
                "room_number": r["room_number"],
                "floor": r["floor"],
                "room_type_id": r["room_type_id"],
                "type_name": r["type_name"],
                "base_price_cents": rate_cents,
                "max_occupancy": r["max_occupancy"],
                "nights": nights,
                "stay_total_cents": stay_total_cents,
            })
        return results

    # =========================================================================
    # RESERVATIONS
    # =========================================================================

    def create_reservation(self, guest_id: int, room_id: int, check_in_str: str, check_out_str: str,
                           num_guests: int, special_requests: Optional[str] = None) -> Dict[str, Any]:
        """
        High-level reservation creation with full business and trigger integrity:
        1. Validates guest existence.
        2. Validates dates and calculates nights.
        3. Validates room existence, operational status, and capacity.
        4. Calculates total amount snapshot.
        5. Inserts reservation; triggers enforce overlap and operational checks.
        """
        guest = self.get_guest(guest_id)
        check_in, check_out, nights = validate_date_range(check_in_str, check_out_str)

        if num_guests < 1:
            raise ValueError("Number of guests must be at least 1.")

        room = self.get_room(room_id)
        if room["status"] != "Available":
            raise ValueError(f"Cannot book Room {room['room_number']}: Operational status is '{room['status']}'.")

        if num_guests > room["max_occupancy"]:
            raise ValueError(
                f"Guest count ({num_guests}) exceeds room capacity ({room['max_occupancy']} for {room['type_name']})."
            )

        nightly_rate_cents = room["base_price_per_night_cents"]
        total_amount_cents = nightly_rate_cents * nights

        try:
            res_id = self.repo.create_reservation(
                guest_id=guest_id,
                room_id=room_id,
                check_in_date=str(check_in),
                check_out_date=str(check_out),
                num_guests=num_guests,
                total_amount_cents=total_amount_cents,
                special_requests=special_requests,
            )
        except sqlite3.IntegrityError as exc:
            msg = str(exc)
            if "Room is already reserved" in msg:
                raise ValueError(
                    f"Booking collision: Room {room['room_number']} is already reserved for the selected dates."
                ) from exc
            if "Room is in Maintenance or Inactive" in msg:
                raise ValueError(f"Room {room['room_number']} is not available for booking (Maintenance/Inactive).") from exc
            if "exceeds maximum occupancy" in msg:
                raise ValueError(f"Guest count exceeds room maximum capacity.") from exc
            raise ValueError(f"Database constraint violation creating reservation: {msg}") from exc

        return {
            "reservation_id": res_id,
            "guest_name": f"{guest['first_name']} {guest['last_name']}",
            "room_number": room["room_number"],
            "type_name": room["type_name"],
            "check_in_date": str(check_in),
            "check_out_date": str(check_out),
            "nights": nights,
            "num_guests": num_guests,
            "nightly_rate_cents": nightly_rate_cents,
            "total_amount_cents": total_amount_cents,
            "status": "Confirmed",
        }

    def list_all_reservations(self, status_filter: Optional[str] = None) -> List[sqlite3.Row]:
        return self.repo.get_all_reservations(status_filter)

    def search_reservations(self, term: str) -> List[sqlite3.Row]:
        if not term.strip():
            return self.repo.get_all_reservations()
        return self.repo.search_reservations(term)

    def get_reservation_details(self, reservation_id: int) -> Dict[str, Any]:
        res = self.repo.get_reservation_by_id(reservation_id)
        if not res:
            raise ValueError(f"Reservation #{reservation_id} not found.")

        payments = self.repo.get_payments_for_reservation(reservation_id)

        # Calculate paid and balance
        total_cents = res["total_amount_cents"]
        paid_cents = sum(p["amount_cents"] for p in payments if p["status"] == "Paid")
        refunded_cents = sum(p["amount_cents"] for p in payments if p["status"] == "Refunded")
        net_paid_cents = paid_cents - refunded_cents
        balance_due_cents = max(0, total_cents - net_paid_cents) if res["status"] != "Cancelled" else 0

        # Calculate nights
        d_in = date.fromisoformat(res["check_in_date"])
        d_out = date.fromisoformat(res["check_out_date"])
        nights = (d_out - d_in).days

        return {
            "reservation_id": res["reservation_id"],
            "status": res["status"],
            "guest_id": res["guest_id"],
            "guest_name": f"{res['first_name']} {res['last_name']}",
            "guest_email": res["email"],
            "guest_phone": res["phone"],
            "room_id": res["room_id"],
            "room_number": res["room_number"],
            "floor": res["floor"],
            "type_name": res["type_name"],
            "check_in_date": res["check_in_date"],
            "check_out_date": res["check_out_date"],
            "nights": nights,
            "num_guests": res["num_guests"],
            "total_amount_cents": total_cents,
            "paid_cents": paid_cents,
            "refunded_cents": refunded_cents,
            "net_paid_cents": net_paid_cents,
            "balance_due_cents": balance_due_cents,
            "special_requests": res["special_requests"] or "None",
            "created_at": res["created_at"],
            "payments": payments,
        }

    def cancel_reservation(self, reservation_id: int) -> Dict[str, Any]:
        details = self.get_reservation_details(reservation_id)
        if details["status"] == "Cancelled":
            raise ValueError(f"Reservation #{reservation_id} is already cancelled.")

        success = self.repo.cancel_reservation(reservation_id)
        if not success:
            raise ValueError(f"Could not cancel reservation #{reservation_id}.")

        has_paid = details["net_paid_cents"] > 0
        return {
            "reservation_id": reservation_id,
            "cancelled": True,
            "net_paid_cents": details["net_paid_cents"],
            "refund_needed": has_paid,
        }

    # =========================================================================
    # PAYMENTS
    # =========================================================================

    def process_payment(self, reservation_id: int, amount_cents: int, payment_method: str) -> int:
        """
        Processes a payment for a reservation:
        - Validates reservation exists and is not cancelled.
        - Checks payment method.
        - Prevents overpayments against outstanding balance.
        - Generates reference identifier.
        """
        details = self.get_reservation_details(reservation_id)
        if details["status"] == "Cancelled":
            raise ValueError(f"Cannot process payment: Reservation #{reservation_id} has been cancelled.")

        allowed_methods = ("Credit Card", "Debit Card", "Cash", "Bank Transfer", "Online")
        if payment_method not in allowed_methods:
            raise ValueError(f"Payment method must be one of: {', '.join(allowed_methods)}")

        if amount_cents <= 0:
            raise ValueError("Payment amount must be greater than zero.")

        balance_due_cents = details["balance_due_cents"]
        if balance_due_cents <= 0:
            raise ValueError(f"Reservation #{reservation_id} is already fully paid. Outstanding balance is $0.00.")

        if amount_cents > balance_due_cents:
            raise ValueError(
                f"Overpayment prevented! Payment amount ({format_cents_to_currency(amount_cents)}) "
                f"exceeds outstanding balance ({format_cents_to_currency(balance_due_cents)})."
            )

        # Generate unique transaction reference
        import uuid
        now_str = datetime.now().strftime("%Y%m%d%H%M%S")
        suffix = uuid.uuid4().hex[:6].upper()
        txn_ref = f"TXN-{now_str}-{suffix}"

        payment_id = self.repo.add_payment(
            reservation_id=reservation_id,
            amount_cents=amount_cents,
            payment_method=payment_method,
            status="Paid",
            transaction_ref=txn_ref,
        )
        return payment_id

    def list_all_payments(self) -> List[sqlite3.Row]:
        return self.repo.get_all_payments()

    def get_payment(self, payment_id: int) -> sqlite3.Row:
        p = self.repo.get_payment_by_id(payment_id)
        if not p:
            raise ValueError(f"Payment record #{payment_id} not found.")
        return p

    def update_payment_status(self, payment_id: int, new_status: str) -> bool:
        self.get_payment(payment_id)
        if new_status not in ("Paid", "Pending", "Refunded"):
            raise ValueError("Payment status must be 'Paid', 'Pending', or 'Refunded'.")
        return self.repo.update_payment_status(payment_id, new_status)

    # =========================================================================
    # REPORTS
    # =========================================================================

    def get_reports(self) -> Dict[str, Any]:
        general = self.repo.get_general_statistics()
        room_types = self.repo.get_room_type_popularity()
        return {
            "general": general,
            "room_types": room_types,
        }
