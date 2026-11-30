"""
Hotel Reservation Management System
Repository Layer: Handles all parameterized SQL operations and data access.
"""

import sqlite3
from typing import List, Optional, Dict, Any, Tuple


class HotelRepository:
    """Encapsulates all direct database queries and CRUD operations."""

    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    # =========================================================================
    # GUESTS
    # =========================================================================

    def add_guest(self, first_name: str, last_name: str, email: str, phone: str, address: Optional[str] = None) -> int:
        cursor = self.conn.cursor()
        query = """
            INSERT INTO Guests (first_name, last_name, email, phone, address)
            VALUES (?, ?, ?, ?, ?);
        """
        cursor.execute(query, (first_name.strip(), last_name.strip(), email.strip(), phone.strip(), address.strip() if address else None))
        self.conn.commit()
        return cursor.lastrowid

    def get_guest_by_id(self, guest_id: int) -> Optional[sqlite3.Row]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM Guests WHERE guest_id = ?;", (guest_id,))
        return cursor.fetchone()

    def get_all_guests(self) -> List[sqlite3.Row]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM Guests ORDER BY guest_id ASC;")
        return cursor.fetchall()

    def search_guests(self, term: str) -> List[sqlite3.Row]:
        cursor = self.conn.cursor()
        pattern = f"%{term.strip()}%"
        query = """
            SELECT * FROM Guests
            WHERE CAST(guest_id AS TEXT) LIKE ?
               OR first_name LIKE ?
               OR last_name LIKE ?
               OR (first_name || ' ' || last_name) LIKE ?
               OR email LIKE ?
               OR phone LIKE ?
            ORDER BY guest_id ASC;
        """
        cursor.execute(query, (pattern, pattern, pattern, pattern, pattern, pattern))
        return cursor.fetchall()

    def update_guest(self, guest_id: int, first_name: str, last_name: str, email: str, phone: str, address: Optional[str]) -> bool:
        cursor = self.conn.cursor()
        query = """
            UPDATE Guests
            SET first_name = ?, last_name = ?, email = ?, phone = ?, address = ?
            WHERE guest_id = ?;
        """
        cursor.execute(query, (first_name.strip(), last_name.strip(), email.strip(), phone.strip(), address.strip() if address else None, guest_id))
        self.conn.commit()
        return cursor.rowcount > 0

    def delete_guest(self, guest_id: int) -> bool:
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM Guests WHERE guest_id = ?;", (guest_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    # =========================================================================
    # ROOM TYPES
    # =========================================================================

    def add_room_type(self, type_name: str, description: Optional[str], base_price_cents: int, max_occupancy: int) -> int:
        cursor = self.conn.cursor()
        query = """
            INSERT INTO RoomTypes (type_name, description, base_price_per_night_cents, max_occupancy)
            VALUES (?, ?, ?, ?);
        """
        cursor.execute(query, (type_name.strip(), description.strip() if description else None, base_price_cents, max_occupancy))
        self.conn.commit()
        return cursor.lastrowid

    def get_room_type_by_id(self, room_type_id: int) -> Optional[sqlite3.Row]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM RoomTypes WHERE room_type_id = ?;", (room_type_id,))
        return cursor.fetchone()

    def get_all_room_types(self) -> List[sqlite3.Row]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM RoomTypes ORDER BY room_type_id ASC;")
        return cursor.fetchall()

    def update_room_type(self, room_type_id: int, type_name: str, description: Optional[str], base_price_cents: int, max_occupancy: int) -> bool:
        cursor = self.conn.cursor()
        query = """
            UPDATE RoomTypes
            SET type_name = ?, description = ?, base_price_per_night_cents = ?, max_occupancy = ?
            WHERE room_type_id = ?;
        """
        cursor.execute(query, (type_name.strip(), description.strip() if description else None, base_price_cents, max_occupancy, room_type_id))
        self.conn.commit()
        return cursor.rowcount > 0

    def delete_room_type(self, room_type_id: int) -> bool:
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM RoomTypes WHERE room_type_id = ?;", (room_type_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    # =========================================================================
    # ROOMS
    # =========================================================================

    def add_room(self, room_number: str, room_type_id: int, floor: int, status: str = "Available") -> int:
        cursor = self.conn.cursor()
        query = """
            INSERT INTO Rooms (room_number, room_type_id, floor, status)
            VALUES (?, ?, ?, ?);
        """
        cursor.execute(query, (room_number.strip(), room_type_id, floor, status))
        self.conn.commit()
        return cursor.lastrowid

    def get_room_by_id(self, room_id: int) -> Optional[sqlite3.Row]:
        cursor = self.conn.cursor()
        query = """
            SELECT r.*, rt.type_name, rt.base_price_per_night_cents, rt.max_occupancy
            FROM Rooms r
            JOIN RoomTypes rt ON r.room_type_id = rt.room_type_id
            WHERE r.room_id = ?;
        """
        cursor.execute(query, (room_id,))
        return cursor.fetchone()

    def get_all_rooms(self) -> List[sqlite3.Row]:
        cursor = self.conn.cursor()
        query = """
            SELECT r.room_id, r.room_number, r.floor, r.status,
                   rt.room_type_id, rt.type_name, rt.base_price_per_night_cents, rt.max_occupancy
            FROM Rooms r
            JOIN RoomTypes rt ON r.room_type_id = rt.room_type_id
            ORDER BY r.floor ASC, r.room_number ASC;
        """
        cursor.execute(query)
        return cursor.fetchall()

    def search_rooms(self, term: str) -> List[sqlite3.Row]:
        cursor = self.conn.cursor()
        pattern = f"%{term.strip()}%"
        query = """
            SELECT r.room_id, r.room_number, r.floor, r.status,
                   rt.room_type_id, rt.type_name, rt.base_price_per_night_cents, rt.max_occupancy
            FROM Rooms r
            JOIN RoomTypes rt ON r.room_type_id = rt.room_type_id
            WHERE r.room_number LIKE ?
               OR rt.type_name LIKE ?
               OR CAST(r.floor AS TEXT) LIKE ?
               OR r.status LIKE ?
            ORDER BY r.room_number ASC;
        """
        cursor.execute(query, (pattern, pattern, pattern, pattern))
        return cursor.fetchall()

    def update_room(self, room_id: int, room_number: str, room_type_id: int, floor: int, status: str) -> bool:
        cursor = self.conn.cursor()
        query = """
            UPDATE Rooms
            SET room_number = ?, room_type_id = ?, floor = ?, status = ?
            WHERE room_id = ?;
        """
        cursor.execute(query, (room_number.strip(), room_type_id, floor, status, room_id))
        self.conn.commit()
        return cursor.rowcount > 0

    def update_room_status(self, room_id: int, status: str) -> bool:
        cursor = self.conn.cursor()
        query = "UPDATE Rooms SET status = ? WHERE room_id = ?;"
        cursor.execute(query, (status, room_id))
        self.conn.commit()
        return cursor.rowcount > 0

    def delete_room(self, room_id: int) -> bool:
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM Rooms WHERE room_id = ?;", (room_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    # =========================================================================
    # RESERVATIONS
    # =========================================================================

    def find_available_rooms(self, check_in_date: str, check_out_date: str, num_guests: int, room_type_id: Optional[int] = None) -> List[sqlite3.Row]:
        """
        Returns all rooms that:
        1. Have operational status = 'Available'
        2. Have max_occupancy >= num_guests
        3. Match room_type_id if specified
        4. Have NO active (status != 'Cancelled') reservation overlapping [check_in_date, check_out_date)
        """
        cursor = self.conn.cursor()
        params = [num_guests, check_out_date, check_in_date]
        type_filter = ""
        if room_type_id is not None:
            type_filter = "AND r.room_type_id = ?"
            params.append(room_type_id)

        query = f"""
            SELECT r.room_id, r.room_number, r.floor, r.status,
                   rt.room_type_id, rt.type_name, rt.base_price_per_night_cents, rt.max_occupancy
            FROM Rooms r
            JOIN RoomTypes rt ON r.room_type_id = rt.room_type_id
            WHERE r.status = 'Available'
              AND rt.max_occupancy >= ?
              {type_filter}
              AND r.room_id NOT IN (
                  SELECT res.room_id
                  FROM Reservations res
                  WHERE res.status != 'Cancelled'
                    AND res.check_in_date < ?
                    AND res.check_out_date > ?
              )
            ORDER BY rt.base_price_per_night_cents ASC, r.room_number ASC;
        """
        cursor.execute(query, params)
        return cursor.fetchall()

    def create_reservation(self, guest_id: int, room_id: int, check_in_date: str, check_out_date: str,
                           num_guests: int, total_amount_cents: int, special_requests: Optional[str] = None) -> int:
        cursor = self.conn.cursor()
        query = """
            INSERT INTO Reservations (guest_id, room_id, check_in_date, check_out_date, num_guests, total_amount_cents, status, special_requests)
            VALUES (?, ?, ?, ?, ?, ?, 'Confirmed', ?);
        """
        cursor.execute(query, (guest_id, room_id, check_in_date, check_out_date, num_guests, total_amount_cents, special_requests))
        self.conn.commit()
        return cursor.lastrowid

    def get_reservation_by_id(self, reservation_id: int) -> Optional[sqlite3.Row]:
        cursor = self.conn.cursor()
        query = """
            SELECT 
                res.*,
                g.first_name, g.last_name, g.email, g.phone,
                rm.room_number, rm.floor,
                rt.type_name, rt.base_price_per_night_cents, rt.max_occupancy,
                COALESCE(SUM(CASE WHEN p.status = 'Paid' THEN p.amount_cents ELSE 0 END), 0) AS total_paid_cents
            FROM Reservations res
            JOIN Guests g ON res.guest_id = g.guest_id
            JOIN Rooms rm ON res.room_id = rm.room_id
            JOIN RoomTypes rt ON rm.room_type_id = rt.room_type_id
            LEFT JOIN Payments p ON res.reservation_id = p.reservation_id
            WHERE res.reservation_id = ?
            GROUP BY res.reservation_id;
        """
        cursor.execute(query, (reservation_id,))
        return cursor.fetchone()

    def get_all_reservations(self, status_filter: Optional[str] = None) -> List[sqlite3.Row]:
        cursor = self.conn.cursor()
        base_query = """
            SELECT 
                res.reservation_id, res.check_in_date, res.check_out_date, res.num_guests,
                res.total_amount_cents, res.status, res.created_at,
                g.guest_id, (g.first_name || ' ' || g.last_name) AS guest_name, g.phone,
                rm.room_id, rm.room_number, rt.type_name,
                COALESCE((
                    SELECT SUM(p.amount_cents)
                    FROM Payments p
                    WHERE p.reservation_id = res.reservation_id AND p.status = 'Paid'
                ), 0) AS total_paid_cents
            FROM Reservations res
            JOIN Guests g ON res.guest_id = g.guest_id
            JOIN Rooms rm ON res.room_id = rm.room_id
            JOIN RoomTypes rt ON rm.room_type_id = rt.room_type_id
        """
        if status_filter:
            query = base_query + " WHERE res.status = ? ORDER BY res.reservation_id DESC;"
            cursor.execute(query, (status_filter,))
        else:
            query = base_query + " ORDER BY res.reservation_id DESC;"
            cursor.execute(query)
        return cursor.fetchall()

    def search_reservations(self, term: str) -> List[sqlite3.Row]:
        cursor = self.conn.cursor()
        pattern = f"%{term.strip()}%"
        query = """
            SELECT 
                res.reservation_id, res.check_in_date, res.check_out_date, res.num_guests,
                res.total_amount_cents, res.status,
                (g.first_name || ' ' || g.last_name) AS guest_name, g.email,
                rm.room_number, rt.type_name
            FROM Reservations res
            JOIN Guests g ON res.guest_id = g.guest_id
            JOIN Rooms rm ON res.room_id = rm.room_id
            JOIN RoomTypes rt ON rm.room_type_id = rt.room_type_id
            WHERE CAST(res.reservation_id AS TEXT) LIKE ?
               OR g.first_name LIKE ?
               OR g.last_name LIKE ?
               OR (g.first_name || ' ' || g.last_name) LIKE ?
               OR rm.room_number LIKE ?
               OR res.status LIKE ?
            ORDER BY res.reservation_id DESC;
        """
        cursor.execute(query, (pattern, pattern, pattern, pattern, pattern, pattern))
        return cursor.fetchall()

    def update_reservation(self, reservation_id: int, room_id: int, check_in_date: str, check_out_date: str,
                           num_guests: int, total_amount_cents: int, status: str, special_requests: Optional[str]) -> bool:
        cursor = self.conn.cursor()
        query = """
            UPDATE Reservations
            SET room_id = ?, check_in_date = ?, check_out_date = ?, num_guests = ?,
                total_amount_cents = ?, status = ?, special_requests = ?, updated_at = DATETIME('now', 'localtime')
            WHERE reservation_id = ?;
        """
        cursor.execute(query, (room_id, check_in_date, check_out_date, num_guests, total_amount_cents, status, special_requests, reservation_id))
        self.conn.commit()
        return cursor.rowcount > 0

    def cancel_reservation(self, reservation_id: int) -> bool:
        cursor = self.conn.cursor()
        query = """
            UPDATE Reservations
            SET status = 'Cancelled', updated_at = DATETIME('now', 'localtime')
            WHERE reservation_id = ? AND status != 'Cancelled';
        """
        cursor.execute(query, (reservation_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    # =========================================================================
    # PAYMENTS
    # =========================================================================

    def add_payment(self, reservation_id: int, amount_cents: int, payment_method: str,
                    status: str = "Paid", transaction_ref: Optional[str] = None) -> int:
        cursor = self.conn.cursor()
        query = """
            INSERT INTO Payments (reservation_id, amount_cents, payment_method, status, transaction_reference)
            VALUES (?, ?, ?, ?, ?);
        """
        cursor.execute(query, (reservation_id, amount_cents, payment_method, status, transaction_ref))
        self.conn.commit()
        return cursor.lastrowid

    def get_payment_by_id(self, payment_id: int) -> Optional[sqlite3.Row]:
        cursor = self.conn.cursor()
        query = """
            SELECT p.*, r.guest_id, r.total_amount_cents, (g.first_name || ' ' || g.last_name) AS guest_name
            FROM Payments p
            JOIN Reservations r ON p.reservation_id = r.reservation_id
            JOIN Guests g ON r.guest_id = g.guest_id
            WHERE p.payment_id = ?;
        """
        cursor.execute(query, (payment_id,))
        return cursor.fetchone()

    def get_payments_for_reservation(self, reservation_id: int) -> List[sqlite3.Row]:
        cursor = self.conn.cursor()
        query = "SELECT * FROM Payments WHERE reservation_id = ? ORDER BY payment_id ASC;"
        cursor.execute(query, (reservation_id,))
        return cursor.fetchall()

    def get_all_payments(self) -> List[sqlite3.Row]:
        cursor = self.conn.cursor()
        query = """
            SELECT p.payment_id, p.reservation_id, p.amount_cents, p.payment_date,
                   p.payment_method, p.status, p.transaction_reference,
                   (g.first_name || ' ' || g.last_name) AS guest_name, rm.room_number
            FROM Payments p
            JOIN Reservations r ON p.reservation_id = r.reservation_id
            JOIN Guests g ON r.guest_id = g.guest_id
            JOIN Rooms rm ON r.room_id = rm.room_id
            ORDER BY p.payment_id DESC;
        """
        cursor.execute(query)
        return cursor.fetchall()

    def update_payment_status(self, payment_id: int, new_status: str) -> bool:
        cursor = self.conn.cursor()
        query = "UPDATE Payments SET status = ? WHERE payment_id = ?;"
        cursor.execute(query, (new_status, payment_id))
        self.conn.commit()
        return cursor.rowcount > 0

    # =========================================================================
    # REPORTS & AGGREGATIONS
    # =========================================================================

    def get_general_statistics(self) -> Dict[str, Any]:
        """Returns key metrics using SQL aggregate queries (COUNT, SUM, GROUP BY)."""
        cursor = self.conn.cursor()

        # Total Guests
        cursor.execute("SELECT COUNT(*) AS total FROM Guests;")
        total_guests = cursor.fetchone()["total"]

        # Rooms stats
        cursor.execute("""
            SELECT 
                COUNT(*) AS total_rooms,
                SUM(CASE WHEN status = 'Available' THEN 1 ELSE 0 END) AS available_rooms,
                SUM(CASE WHEN status = 'Maintenance' THEN 1 ELSE 0 END) AS maintenance_rooms,
                SUM(CASE WHEN status = 'Inactive' THEN 1 ELSE 0 END) AS inactive_rooms
            FROM Rooms;
        """)
        room_stats = cursor.fetchone()

        # Reservations stats
        cursor.execute("""
            SELECT 
                COUNT(*) AS total_reservations,
                SUM(CASE WHEN status = 'Confirmed' THEN 1 ELSE 0 END) AS confirmed_reservations,
                SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END) AS completed_reservations,
                SUM(CASE WHEN status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled_reservations
            FROM Reservations;
        """)
        res_stats = cursor.fetchone()

        # Revenue and Payments
        cursor.execute("""
            SELECT 
                COALESCE(SUM(CASE WHEN status = 'Paid' THEN amount_cents ELSE 0 END), 0) AS total_paid_cents,
                COALESCE(SUM(CASE WHEN status = 'Refunded' THEN amount_cents ELSE 0 END), 0) AS total_refunded_cents
            FROM Payments;
        """)
        payment_stats = cursor.fetchone()

        # Outstanding balance across non-cancelled reservations
        cursor.execute("""
            SELECT 
                COALESCE(SUM(
                    r.total_amount_cents - COALESCE(p_sub.paid_cents, 0)
                ), 0) AS outstanding_cents
            FROM Reservations r
            LEFT JOIN (
                SELECT reservation_id, SUM(amount_cents) AS paid_cents
                FROM Payments
                WHERE status = 'Paid'
                GROUP BY reservation_id
            ) p_sub ON r.reservation_id = p_sub.reservation_id
            WHERE r.status != 'Cancelled'
              AND (r.total_amount_cents - COALESCE(p_sub.paid_cents, 0)) > 0;
        """)
        outstanding_row = cursor.fetchone()
        outstanding_cents = outstanding_row["outstanding_cents"] if outstanding_row else 0

        return {
            "total_guests": total_guests,
            "total_rooms": room_stats["total_rooms"],
            "available_rooms": room_stats["available_rooms"],
            "maintenance_rooms": room_stats["maintenance_rooms"],
            "inactive_rooms": room_stats["inactive_rooms"],
            "total_reservations": res_stats["total_reservations"],
            "confirmed_reservations": res_stats["confirmed_reservations"],
            "completed_reservations": res_stats["completed_reservations"],
            "cancelled_reservations": res_stats["cancelled_reservations"],
            "total_paid_cents": payment_stats["total_paid_cents"],
            "total_refunded_cents": payment_stats["total_refunded_cents"],
            "outstanding_cents": outstanding_cents,
        }

    def get_room_type_popularity(self) -> List[sqlite3.Row]:
        """Returns booking count and revenue grouped by room type."""
        cursor = self.conn.cursor()
        query = """
            SELECT 
                rt.room_type_id,
                rt.type_name,
                rt.base_price_per_night_cents,
                COUNT(r.reservation_id) AS booking_count,
                COALESCE(SUM(CASE WHEN r.status != 'Cancelled' THEN r.total_amount_cents ELSE 0 END), 0) AS total_revenue_cents
            FROM RoomTypes rt
            LEFT JOIN Rooms rm ON rt.room_type_id = rm.room_type_id
            LEFT JOIN Reservations r ON rm.room_id = r.room_id
            GROUP BY rt.room_type_id, rt.type_name
            ORDER BY booking_count DESC, total_revenue_cents DESC;
        """
        cursor.execute(query)
        return cursor.fetchall()
