#!/usr/bin/env python3
"""
Hotel Reservation Management System
Term Project - Part 1: Database Setup and Programming Language Connectivity
"""

from datetime import date
import sqlite3
from database.init_db import init_database, get_connection


# ============================================================================
# SELECT QUERIES (Tasks 5 & 6)
# ============================================================================

def list_rooms(conn: sqlite3.Connection) -> None:
    """Executes a SELECT JOIN query to list all rooms and their room types."""
    query = """
        SELECT r.room_id, r.room_number, rt.type_name, r.floor,
               rt.price_per_night, rt.max_occupancy, r.status
        FROM Rooms r
        JOIN RoomTypes rt ON r.room_type_id = rt.room_type_id
        ORDER BY r.room_number;
    """
    rows = conn.execute(query).fetchall()

    print(f"\n{'ID':<4} {'Room':<7} {'Type':<15} {'Floor':<7} {'Price/Night':<13} {'Max Guests':<11} {'Status'}")
    print("-" * 72)
    for r in rows:
        print(
            f"{r['room_id']:<4} {r['room_number']:<7} {r['type_name']:<15} "
            f"{r['floor']:<7} ${r['price_per_night']:<12.2f} {r['max_occupancy']:<11} {r['status']}"
        )


def list_guests(conn: sqlite3.Connection) -> None:
    """Lists all registered guests."""
    rows = conn.execute("SELECT * FROM Guests ORDER BY guest_id;").fetchall()
    print(f"\n{'ID':<4} {'Full Name':<22} {'Email':<30} {'Phone'}")
    print("-" * 72)
    for g in rows:
        full_name = f"{g['first_name']} {g['last_name']}"
        print(f"{g['guest_id']:<4} {full_name:<22} {g['email']:<30} {g['phone']}")


def list_reservations(conn: sqlite3.Connection) -> None:
    """Lists all reservations along with guest, room, and total paid information."""
    query = """
        SELECT res.reservation_id,
               g.first_name || ' ' || g.last_name AS guest_name,
               rm.room_number,
               rt.type_name,
               res.check_in_date,
               res.check_out_date,
               res.total_amount,
               COALESCE(SUM(p.amount), 0) AS paid_amount,
               res.status
        FROM Reservations res
        JOIN Guests g ON res.guest_id = g.guest_id
        JOIN Rooms rm ON res.room_id = rm.room_id
        JOIN RoomTypes rt ON rm.room_type_id = rt.room_type_id
        LEFT JOIN Payments p ON res.reservation_id = p.reservation_id
        GROUP BY res.reservation_id
        ORDER BY res.reservation_id;
    """
    rows = conn.execute(query).fetchall()
    print(
        f"\n{'ID':<4} {'Guest':<20} {'Room':<6} {'Type':<14} "
        f"{'Check-In':<11} {'Check-Out':<11} {'Total':<10} {'Paid':<10} {'Status'}"
    )
    print("-" * 98)
    for r in rows:
        print(
            f"{r['reservation_id']:<4} {r['guest_name']:<20} {r['room_number']:<6} {r['type_name']:<14} "
            f"{r['check_in_date']:<11} {r['check_out_date']:<11} "
            f"${r['total_amount']:<9.2f} ${r['paid_amount']:<9.2f} {r['status']}"
        )


def search_reservations_by_guest(conn: sqlite3.Connection) -> None:
    """Accepts user input and executes a parameterized SELECT query (Task 6)."""
    keyword = input("Enter guest name to search: ").strip()
    if not keyword:
        print("[!] Search keyword cannot be empty.")
        return

    query = """
        SELECT res.reservation_id,
               g.first_name || ' ' || g.last_name AS guest_name,
               rm.room_number,
               res.check_in_date,
               res.check_out_date,
               res.total_amount,
               res.status
        FROM Reservations res
        JOIN Guests g ON res.guest_id = g.guest_id
        JOIN Rooms rm ON res.room_id = rm.room_id
        WHERE g.first_name LIKE ? OR g.last_name LIKE ?
              OR (g.first_name || ' ' || g.last_name) LIKE ?
        ORDER BY res.reservation_id;
    """
    pattern = f"%{keyword}%"
    rows = conn.execute(query, (pattern, pattern, pattern)).fetchall()

    if not rows:
        print(f"\nNo reservations found matching '{keyword}'.")
        return

    print(f"\n{'ID':<4} {'Guest':<22} {'Room':<6} {'Check-In':<12} {'Check-Out':<12} {'Total':<10} {'Status'}")
    print("-" * 78)
    for r in rows:
        print(
            f"{r['reservation_id']:<4} {r['guest_name']:<22} {r['room_number']:<6} "
            f"{r['check_in_date']:<12} {r['check_out_date']:<12} ${r['total_amount']:<9.2f} {r['status']}"
        )


def search_available_rooms(conn: sqlite3.Connection) -> None:
    """Finds available rooms for a given date range and guest count using a parameterized query."""
    check_in = input("Check-in date (YYYY-MM-DD): ").strip()
    check_out = input("Check-out date (YYYY-MM-DD): ").strip()
    guests_str = input("Number of guests: ").strip()

    try:
        d_in = date.fromisoformat(check_in)
        d_out = date.fromisoformat(check_out)
        num_guests = int(guests_str)
        if d_out <= d_in or num_guests < 1:
            print("[!] Check-out must be after check-in, and guest count must be at least 1.")
            return
    except ValueError:
        print("[!] Invalid date format (use YYYY-MM-DD) or guest count.")
        return

    query = """
        SELECT r.room_id, r.room_number, rt.type_name, r.floor,
               rt.price_per_night, rt.max_occupancy
        FROM Rooms r
        JOIN RoomTypes rt ON r.room_type_id = rt.room_type_id
        WHERE r.status = 'Available'
          AND rt.max_occupancy >= ?
          AND r.room_id NOT IN (
              SELECT room_id FROM Reservations
              WHERE status != 'Cancelled'
                AND check_in_date < ?
                AND check_out_date > ?
          )
        ORDER BY rt.price_per_night;
    """
    rows = conn.execute(query, (num_guests, check_out, check_in)).fetchall()
    nights = (d_out - d_in).days

    if not rows:
        print("\nNo available rooms found for the selected dates and capacity.")
        return

    print(f"\nAvailable Rooms ({nights} nights):")
    print(f"{'ID':<4} {'Room':<7} {'Type':<15} {'Floor':<7} {'Nightly':<11} {'Total Price'}")
    print("-" * 60)
    for r in rows:
        total = r["price_per_night"] * nights
        print(
            f"{r['room_id']:<4} {r['room_number']:<7} {r['type_name']:<15} "
            f"{r['floor']:<7} ${r['price_per_night']:<10.2f} ${total:.2f}"
        )


# ============================================================================
# INSERT, UPDATE, DELETE OPERATIONS (Task 7)
# ============================================================================

def add_guest(conn: sqlite3.Connection) -> None:
    """Inserts a new guest using a parameterized INSERT statement."""
    first_name = input("First name: ").strip()
    last_name = input("Last name: ").strip()
    email = input("Email: ").strip()
    phone = input("Phone: ").strip()

    if not (first_name and last_name and email and phone):
        print("[!] All fields are required.")
        return

    try:
        cursor = conn.execute(
            "INSERT INTO Guests (first_name, last_name, email, phone) VALUES (?, ?, ?, ?);",
            (first_name, last_name, email, phone),
        )
        conn.commit()
        print(f"[SUCCESS] Guest added with ID #{cursor.lastrowid}.")
    except sqlite3.Error as err:
        conn.rollback()
        print(f"[DATABASE ERROR] Could not add guest: {err}")


def create_reservation(conn: sqlite3.Connection) -> None:
    """Creates a new reservation (and optional payment) using parameterized INSERT queries."""
    try:
        guest_id = int(input("Guest ID: ").strip())
        room_id = int(input("Room ID: ").strip())
        check_in = input("Check-in date (YYYY-MM-DD): ").strip()
        check_out = input("Check-out date (YYYY-MM-DD): ").strip()
        num_guests = int(input("Number of guests: ").strip())
        d_in = date.fromisoformat(check_in)
        d_out = date.fromisoformat(check_out)
    except ValueError:
        print("[!] Invalid numeric ID, guest count, or date format (YYYY-MM-DD).")
        return

    if d_out <= d_in or num_guests < 1:
        print("[!] Check-out must be after check-in, and guest count must be >= 1.")
        return

    room = conn.execute(
        """
        SELECT r.room_number, r.status, rt.price_per_night, rt.max_occupancy
        FROM Rooms r
        JOIN RoomTypes rt ON r.room_type_id = rt.room_type_id
        WHERE r.room_id = ?;
        """,
        (room_id,),
    ).fetchone()

    if not room:
        print(f"[!] Room ID #{room_id} does not exist.")
        return
    if room["status"] != "Available":
        print(f"[!] Room {room['room_number']} is currently under maintenance.")
        return
    if num_guests > room["max_occupancy"]:
        print(f"[!] Guest count exceeds room capacity (max {room['max_occupancy']}).")
        return

    conflict = conn.execute(
        """
        SELECT 1 FROM Reservations
        WHERE room_id = ? AND status != 'Cancelled'
          AND check_in_date < ? AND check_out_date > ?;
        """,
        (room_id, check_out, check_in),
    ).fetchone()
    if conflict:
        print(f"[!] Room {room['room_number']} is already booked for those dates.")
        return

    nights = (d_out - d_in).days
    total_amount = room["price_per_night"] * nights

    try:
        cursor = conn.execute(
            """
            INSERT INTO Reservations
                (guest_id, room_id, check_in_date, check_out_date, num_guests, total_amount, status)
            VALUES (?, ?, ?, ?, ?, ?, 'Confirmed');
            """,
            (guest_id, room_id, check_in, check_out, num_guests, total_amount),
        )
        res_id = cursor.lastrowid

        pay_now = input(f"Total is ${total_amount:.2f}. Record full payment now? (y/N): ").strip().lower()
        if pay_now == "y":
            method = input("Payment method (Cash / Credit Card / Debit Card / Bank Transfer): ").strip()
            conn.execute(
                "INSERT INTO Payments (reservation_id, amount, payment_method) VALUES (?, ?, ?);",
                (res_id, total_amount, method),
            )

        conn.commit()
        print(f"[SUCCESS] Reservation #{res_id} created (Total: ${total_amount:.2f}).")
    except sqlite3.Error as err:
        conn.rollback()
        print(f"[DATABASE ERROR] Could not create reservation: {err}")


def update_reservation_status(conn: sqlite3.Connection) -> None:
    """Updates a reservation's status using a parameterized UPDATE statement."""
    try:
        res_id = int(input("Reservation ID to update: ").strip())
    except ValueError:
        print("[!] Invalid Reservation ID.")
        return

    new_status = input("New status (Confirmed / Completed / Cancelled): ").strip()
    try:
        cursor = conn.execute(
            "UPDATE Reservations SET status = ? WHERE reservation_id = ?;",
            (new_status, res_id),
        )
        conn.commit()
        if cursor.rowcount == 0:
            print(f"[!] Reservation #{res_id} not found.")
        else:
            print(f"[SUCCESS] Reservation #{res_id} status updated to '{new_status}'.")
    except sqlite3.Error as err:
        conn.rollback()
        print(f"[DATABASE ERROR] Could not update reservation: {err}")


def delete_guest(conn: sqlite3.Connection) -> None:
    """Deletes a guest by ID using a parameterized DELETE statement."""
    try:
        guest_id = int(input("Guest ID to delete: ").strip())
    except ValueError:
        print("[!] Invalid Guest ID.")
        return

    try:
        cursor = conn.execute("DELETE FROM Guests WHERE guest_id = ?;", (guest_id,))
        conn.commit()
        if cursor.rowcount == 0:
            print(f"[!] Guest #{guest_id} not found.")
        else:
            print(f"[SUCCESS] Guest #{guest_id} deleted.")
    except sqlite3.Error as err:
        conn.rollback()
        print(f"[DATABASE ERROR] Cannot delete guest #{guest_id}: {err}")


# ============================================================================
# MAIN PROGRAM LOOP & RESOURCE CLEANUP (Tasks 4 & 8)
# ============================================================================

def main() -> None:
    init_database()
    conn = None

    try:
        conn = get_connection()
        print("\nConnected to SQLite database successfully.")

        while True:
            print("\n=== HOTEL RESERVATION MANAGEMENT (PART 1) ===")
            print("1. List All Rooms (SELECT)")
            print("2. List All Guests (SELECT)")
            print("3. List All Reservations & Payments (SELECT JOIN)")
            print("4. Search Reservations by Guest Name (Parameterized SELECT)")
            print("5. Search Available Rooms by Date (Parameterized SELECT)")
            print("6. Add New Guest (INSERT)")
            print("7. Create Reservation & Payment (INSERT)")
            print("8. Update Reservation Status (UPDATE)")
            print("9. Delete Guest (DELETE)")
            print("0. Exit")

            choice = input("Select an option (0-9): ").strip()

            if choice == "1":
                list_rooms(conn)
            elif choice == "2":
                list_guests(conn)
            elif choice == "3":
                list_reservations(conn)
            elif choice == "4":
                search_reservations_by_guest(conn)
            elif choice == "5":
                search_available_rooms(conn)
            elif choice == "6":
                add_guest(conn)
            elif choice == "7":
                create_reservation(conn)
            elif choice == "8":
                update_reservation_status(conn)
            elif choice == "9":
                delete_guest(conn)
            elif choice == "0":
                print("Closing database connection. Goodbye!")
                break
            else:
                print("[!] Invalid choice. Please enter a number between 0 and 9.")

    except KeyboardInterrupt:
        print("\nProgram interrupted by user.")
    except sqlite3.Error as err:
        print(f"\n[CRITICAL DATABASE ERROR] {err}")
    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    main()
