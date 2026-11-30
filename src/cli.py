"""
Hotel Reservation Management System
Console Application Interface (CLI): Provides interactive terminal menus.
"""

import sys
from typing import Optional, List, Dict, Any

from src.services import (
    HotelService,
    format_cents_to_currency,
    parse_currency_to_cents,
    validate_iso_date,
    validate_date_range,
)


class HotelCLI:
    """Terminal user interface for the Hotel Reservation Management System."""

    def __init__(self, service: HotelService):
        self.service = service

    # -------------------------------------------------------------------------
    # Helper Display & Input Methods
    # -------------------------------------------------------------------------

    @staticmethod
    def print_header(title: str):
        print("\n" + "=" * 70)
        print(f" {title.upper()}")
        print("=" * 70)

    @staticmethod
    def print_section(title: str):
        print("\n" + "-" * 70)
        print(f" {title}")
        print("-" * 70)

    @staticmethod
    def prompt(message: str, default: Optional[str] = None) -> str:
        prompt_str = f"{message} [{default}]: " if default is not None else f"{message}: "
        try:
            val = input(prompt_str).strip()
            if not val and default is not None:
                return default
            return val
        except (KeyboardInterrupt, EOFError):
            print("\nOperation cancelled.")
            return ""

    @staticmethod
    def prompt_int(message: str, default: Optional[int] = None) -> Optional[int]:
        while True:
            val_str = HotelCLI.prompt(message, str(default) if default is not None else None)
            if not val_str:
                return default
            try:
                return int(val_str)
            except ValueError:
                print("Invalid integer. Please enter a valid number.")

    # -------------------------------------------------------------------------
    # Main Menu Loop
    # -------------------------------------------------------------------------

    def run(self):
        """Starts the interactive console loop."""
        while True:
            self.print_header("Hotel Reservation Management System")
            print(" 1. Guest Management")
            print(" 2. Room Management")
            print(" 3. Room Type Management")
            print(" 4. Reservation Management")
            print(" 5. Available Room Search")
            print(" 6. Payment Management")
            print(" 7. Reports and Statistics")
            print(" 8. Exit")
            print("=" * 70)

            choice = self.prompt("Select an option (1-8)")
            if choice == "1":
                self.menu_guests()
            elif choice == "2":
                self.menu_rooms()
            elif choice == "3":
                self.menu_room_types()
            elif choice == "4":
                self.menu_reservations()
            elif choice == "5":
                self.menu_available_rooms()
            elif choice == "6":
                self.menu_payments()
            elif choice == "7":
                self.menu_reports()
            elif choice == "8":
                print("\nThank you for using the Hotel Reservation Management System. Goodbye!")
                break
            else:
                print("\n[!] Invalid choice. Please choose an option between 1 and 8.")

    # =========================================================================
    # 1. GUEST MANAGEMENT
    # =========================================================================

    def menu_guests(self):
        while True:
            self.print_section("Guest Management")
            print(" 1. List All Guests")
            print(" 2. Search Guest (ID, Name, Email, Phone)")
            print(" 3. Add New Guest")
            print(" 4. Update Guest Information")
            print(" 5. Delete Guest")
            print(" 0. Back to Main Menu")

            choice = self.prompt("Select an option (0-5)")
            if choice == "1":
                self._list_guests()
            elif choice == "2":
                self._search_guests()
            elif choice == "3":
                self._add_guest()
            elif choice == "4":
                self._update_guest()
            elif choice == "5":
                self._delete_guest()
            elif choice == "0":
                break
            else:
                print("Invalid option.")

    def _list_guests(self, guests: Optional[List[Any]] = None):
        if guests is None:
            guests = self.service.list_all_guests()

        if not guests:
            print("\nNo guests found.")
            return

        print(f"\n{'ID':<5} {'Name':<24} {'Email':<30} {'Phone':<16} {'Address'}")
        print("-" * 90)
        for g in guests:
            name = f"{g['first_name']} {g['last_name']}"
            addr = g["address"] or "-"
            print(f"{g['guest_id']:<5} {name:<24} {g['email']:<30} {g['phone']:<16} {addr}")

    def _search_guests(self):
        term = self.prompt("Enter search term (ID, Name, Email, or Phone)")
        if not term:
            return
        results = self.service.search_guests(term)
        self._list_guests(results)

    def _add_guest(self):
        print("\n--- Register New Guest ---")
        first_name = self.prompt("First name")
        last_name = self.prompt("Last name")
        email = self.prompt("Email address")
        phone = self.prompt("Phone number")
        address = self.prompt("Address (optional)")

        if not first_name or not last_name or not email or not phone:
            print("[!] Operation aborted: First name, last name, email, and phone are required.")
            return

        try:
            guest_id = self.service.register_guest(first_name, last_name, email, phone, address)
            print(f"\n[SUCCESS] Guest #{guest_id} ({first_name} {last_name}) successfully registered.")
        except ValueError as err:
            print(f"\n[ERROR] {err}")

    def _update_guest(self):
        guest_id = self.prompt_int("Enter Guest ID to update")
        if not guest_id:
            return
        try:
            g = self.service.get_guest(guest_id)
        except ValueError as err:
            print(f"[ERROR] {err}")
            return

        print(f"\nUpdating Guest #{g['guest_id']} ({g['first_name']} {g['last_name']})")
        print("(Press Enter to keep current value)")
        first_name = self.prompt("First name", g["first_name"])
        last_name = self.prompt("Last name", g["last_name"])
        email = self.prompt("Email", g["email"])
        phone = self.prompt("Phone", g["phone"])
        address = self.prompt("Address", g["address"] or "")

        try:
            self.service.update_guest(guest_id, first_name, last_name, email, phone, address)
            print(f"\n[SUCCESS] Guest #{guest_id} updated successfully.")
        except ValueError as err:
            print(f"\n[ERROR] {err}")

    def _delete_guest(self):
        guest_id = self.prompt_int("Enter Guest ID to delete")
        if not guest_id:
            return
        try:
            g = self.service.get_guest(guest_id)
            confirm = self.prompt(f"Are you sure you want to delete Guest #{guest_id} ({g['first_name']} {g['last_name']})? (y/N)")
            if confirm.lower() != "y":
                print("Deletion cancelled.")
                return
            self.service.delete_guest(guest_id)
            print(f"\n[SUCCESS] Guest #{guest_id} deleted successfully.")
        except ValueError as err:
            print(f"\n[ERROR] {err}")

    # =========================================================================
    # 2. ROOM MANAGEMENT
    # =========================================================================

    def menu_rooms(self):
        while True:
            self.print_section("Room Management")
            print(" 1. List All Rooms")
            print(" 2. Search Room")
            print(" 3. Add New Room")
            print(" 4. Update Room Information")
            print(" 5. Change Room Operational Status")
            print(" 6. Delete Room")
            print(" 0. Back to Main Menu")

            choice = self.prompt("Select an option (0-6)")
            if choice == "1":
                self._list_rooms()
            elif choice == "2":
                self._search_rooms()
            elif choice == "3":
                self._add_room()
            elif choice == "4":
                self._update_room()
            elif choice == "5":
                self._change_room_status()
            elif choice == "6":
                self._delete_room()
            elif choice == "0":
                break
            else:
                print("Invalid option.")

    def _list_rooms(self, rooms: Optional[List[Any]] = None):
        if rooms is None:
            rooms = self.service.list_all_rooms()

        if not rooms:
            print("\nNo rooms found.")
            return

        print(f"\n{'ID':<5} {'Room':<8} {'Type':<18} {'Floor':<7} {'Price/Night':<14} {'Capacity':<10} {'Status'}")
        print("-" * 80)
        for r in rooms:
            price_str = format_cents_to_currency(r["base_price_per_night_cents"])
            print(f"{r['room_id']:<5} {r['room_number']:<8} {r['type_name']:<18} {r['floor']:<7} {price_str:<14} {r['max_occupancy']:<10} {r['status']}")

    def _search_rooms(self):
        term = self.prompt("Enter search term (Room number, Type, Floor, Status)")
        if not term:
            return
        results = self.service.search_rooms(term)
        self._list_rooms(results)

    def _add_room(self):
        print("\n--- Add New Room ---")
        room_types = self.service.list_all_room_types()
        if not room_types:
            print("[!] No room types available. Please add a room type first.")
            return

        print("\nAvailable Room Types:")
        for rt in room_types:
            print(f"  [{rt['room_type_id']}] {rt['type_name']} ({format_cents_to_currency(rt['base_price_per_night_cents'])}/night)")

        room_number = self.prompt("Room number")
        room_type_id = self.prompt_int("Room type ID")
        floor = self.prompt_int("Floor (0 for Ground)", 1)
        status = self.prompt("Operational Status (Available, Maintenance, Inactive)", "Available")

        if not room_number or room_type_id is None or floor is None:
            print("[!] Incomplete input.")
            return

        try:
            room_id = self.service.register_room(room_number, room_type_id, floor, status)
            print(f"\n[SUCCESS] Room #{room_id} (Room {room_number}) successfully created.")
        except ValueError as err:
            print(f"\n[ERROR] {err}")

    def _update_room(self):
        room_id = self.prompt_int("Enter Room ID to update")
        if not room_id:
            return
        try:
            r = self.service.get_room(room_id)
        except ValueError as err:
            print(f"[ERROR] {err}")
            return

        print(f"\nUpdating Room #{r['room_id']} (Current: Room {r['room_number']}, Floor {r['floor']}, Status {r['status']})")
        room_number = self.prompt("Room number", r["room_number"])
        room_type_id = self.prompt_int("Room type ID", r["room_type_id"])
        floor = self.prompt_int("Floor", r["floor"])
        status = self.prompt("Status (Available, Maintenance, Inactive)", r["status"])

        try:
            self.service.update_room(room_id, room_number, room_type_id, floor, status)
            print(f"\n[SUCCESS] Room #{room_id} updated successfully.")
        except ValueError as err:
            print(f"\n[ERROR] {err}")

    def _change_room_status(self):
        room_id = self.prompt_int("Enter Room ID")
        if not room_id:
            return
        try:
            r = self.service.get_room(room_id)
            print(f"Room {r['room_number']} current operational status: {r['status']}")
            new_status = self.prompt("Enter new status (Available, Maintenance, Inactive)")
            if not new_status:
                return
            self.service.change_room_status(room_id, new_status)
            print(f"\n[SUCCESS] Room {r['room_number']} status changed to '{new_status}'.")
        except ValueError as err:
            print(f"\n[ERROR] {err}")

    def _delete_room(self):
        room_id = self.prompt_int("Enter Room ID to delete")
        if not room_id:
            return
        try:
            r = self.service.get_room(room_id)
            confirm = self.prompt(f"Are you sure you want to delete Room {r['room_number']}? (y/N)")
            if confirm.lower() != "y":
                print("Deletion cancelled.")
                return
            self.service.delete_room(room_id)
            print(f"\n[SUCCESS] Room #{room_id} deleted successfully.")
        except ValueError as err:
            print(f"\n[ERROR] {err}")

    # =========================================================================
    # 3. ROOM TYPE MANAGEMENT
    # =========================================================================

    def menu_room_types(self):
        while True:
            self.print_section("Room Type Management")
            print(" 1. List Room Types")
            print(" 2. Add Room Type")
            print(" 3. Update Room Type")
            print(" 4. Delete Room Type")
            print(" 0. Back to Main Menu")

            choice = self.prompt("Select an option (0-4)")
            if choice == "1":
                self._list_room_types()
            elif choice == "2":
                self._add_room_type()
            elif choice == "3":
                self._update_room_type()
            elif choice == "4":
                self._delete_room_type()
            elif choice == "0":
                break
            else:
                print("Invalid option.")

    def _list_room_types(self):
        types = self.service.list_all_room_types()
        if not types:
            print("\nNo room types found.")
            return

        print(f"\n{'ID':<5} {'Name':<20} {'Price/Night':<14} {'Capacity':<10} {'Description'}")
        print("-" * 80)
        for rt in types:
            p_str = format_cents_to_currency(rt["base_price_per_night_cents"])
            desc = rt["description"] or "-"
            print(f"{rt['room_type_id']:<5} {rt['type_name']:<20} {p_str:<14} {rt['max_occupancy']:<10} {desc}")

    def _add_room_type(self):
        print("\n--- Add Room Type ---")
        name = self.prompt("Type name")
        desc = self.prompt("Description (optional)")
        price_str = self.prompt("Base price per night (e.g. 120.00)")
        max_occ = self.prompt_int("Max occupancy (guests)", 2)

        if not name or not price_str or max_occ is None:
            print("[!] Incomplete input.")
            return

        try:
            cents = parse_currency_to_cents(price_str)
            rt_id = self.service.register_room_type(name, desc, cents, max_occ)
            print(f"\n[SUCCESS] Room type #{rt_id} '{name}' registered successfully.")
        except ValueError as err:
            print(f"\n[ERROR] {err}")

    def _update_room_type(self):
        rt_id = self.prompt_int("Enter Room Type ID to update")
        if not rt_id:
            return
        try:
            rt = self.service.get_room_type(rt_id)
        except ValueError as err:
            print(f"[ERROR] {err}")
            return

        current_price_str = f"{rt['base_price_per_night_cents'] / 100:.2f}"
        name = self.prompt("Type name", rt["type_name"])
        desc = self.prompt("Description", rt["description"] or "")
        price_str = self.prompt("Base price per night", current_price_str)
        max_occ = self.prompt_int("Max occupancy", rt["max_occupancy"])

        try:
            cents = parse_currency_to_cents(price_str)
            self.service.update_room_type(rt_id, name, desc, cents, max_occ)
            print(f"\n[SUCCESS] Room type #{rt_id} updated successfully.")
        except ValueError as err:
            print(f"\n[ERROR] {err}")

    def _delete_room_type(self):
        rt_id = self.prompt_int("Enter Room Type ID to delete")
        if not rt_id:
            return
        try:
            rt = self.service.get_room_type(rt_id)
            confirm = self.prompt(f"Are you sure you want to delete Room Type '{rt['type_name']}'? (y/N)")
            if confirm.lower() != "y":
                print("Deletion cancelled.")
                return
            self.service.delete_room_type(rt_id)
            print(f"\n[SUCCESS] Room type #{rt_id} deleted successfully.")
        except ValueError as err:
            print(f"\n[ERROR] {err}")

    # =========================================================================
    # 4. RESERVATION MANAGEMENT
    # =========================================================================

    def menu_reservations(self):
        while True:
            self.print_section("Reservation Management")
            print(" 1. Create New Reservation")
            print(" 2. List All Reservations")
            print(" 3. Search Reservations")
            print(" 4. View Reservation Details")
            print(" 5. Cancel Reservation")
            print(" 0. Back to Main Menu")

            choice = self.prompt("Select an option (0-5)")
            if choice == "1":
                self._create_reservation()
            elif choice == "2":
                self._list_reservations()
            elif choice == "3":
                self._search_reservations()
            elif choice == "4":
                self._view_reservation_details()
            elif choice == "5":
                self._cancel_reservation()
            elif choice == "0":
                break
            else:
                print("Invalid option.")

    def _create_reservation(self):
        """
        Interactive 10-step wizard to create a reservation.
        """
        self.print_header("New Reservation Wizard")

        # Step 1: Select Guest
        print("\nStep 1: Select an existing guest")
        guest_search = self.prompt("Enter Guest ID or search by name/email")
        if not guest_search:
            return

        guests = self.service.search_guests(guest_search)
        if not guests:
            print("[!] No guest found matching that search. Please register the guest first.")
            return

        print("\nMatching Guests:")
        for g in guests[:5]:
            print(f"  [{g['guest_id']}] {g['first_name']} {g['last_name']} ({g['email']}, {g['phone']})")

        guest_id = self.prompt_int("Enter Guest ID to select")
        if not guest_id:
            return
        try:
            guest = self.service.get_guest(guest_id)
        except ValueError as err:
            print(f"[ERROR] {err}")
            return

        # Step 2 & 3: Dates
        print(f"\nBooking for: {guest['first_name']} {guest['last_name']}")
        check_in_str = self.prompt("Step 2: Check-in date (YYYY-MM-DD)")
        check_out_str = self.prompt("Step 3: Check-out date (YYYY-MM-DD)")

        # Step 4: Number of guests
        num_guests = self.prompt_int("Step 4: Number of guests", 1)
        if num_guests is None or num_guests < 1:
            print("[!] Guest count must be at least 1.")
            return

        # Step 5: Search available rooms
        try:
            available_rooms = self.service.search_available_rooms(check_in_str, check_out_str, num_guests)
        except ValueError as err:
            print(f"\n[ERROR] {err}")
            return

        if not available_rooms:
            print(f"\n[!] No rooms available for {num_guests} guests from {check_in_str} to {check_out_str}.")
            return

        print(f"\nStep 5: Available Rooms ({len(available_rooms)} found):")
        print(f"{'Room ID':<9} {'Room #':<8} {'Type':<18} {'Floor':<7} {'Price/Night':<14} {'Total Stay'}")
        print("-" * 75)
        for rm in available_rooms:
            p_night = format_cents_to_currency(rm["base_price_cents"])
            p_total = format_cents_to_currency(rm["stay_total_cents"])
            print(f"{rm['room_id']:<9} {rm['room_number']:<8} {rm['type_name']:<18} {rm['floor']:<7} {p_night:<14} {p_total}")

        # Step 6: Select room
        room_id = self.prompt_int("\nStep 6: Select Room ID")
        if not room_id:
            return

        selected_room = next((rm for rm in available_rooms if rm["room_id"] == room_id), None)
        if not selected_room:
            print("[!] Selected Room ID is not in the list of available rooms.")
            return

        special_requests = self.prompt("Special requests (optional)")

        # Step 7 & 8: Summary
        nights = selected_room["nights"]
        total_cents = selected_room["stay_total_cents"]

        self.print_section("Reservation Summary")
        print(f" Guest:            {guest['first_name']} {guest['last_name']} ({guest['email']})")
        print(f" Room:             Room {selected_room['room_number']} ({selected_room['type_name']})")
        print(f" Dates:            {check_in_str} to {check_out_str} ({nights} nights)")
        print(f" Guests:           {num_guests} (Max: {selected_room['max_occupancy']})")
        print(f" Nightly Rate:     {format_cents_to_currency(selected_room['base_price_cents'])}")
        print(f" Total Price:      {format_cents_to_currency(total_cents)}")
        if special_requests:
            print(f" Special Requests: {special_requests}")

        # Step 9: Confirmation
        confirm = self.prompt("\nStep 9: Confirm and save reservation? (y/N)")
        if confirm.lower() != "y":
            print("Reservation cancelled by user.")
            return

        # Step 10: Save
        try:
            res_info = self.service.create_reservation(
                guest_id=guest_id,
                room_id=room_id,
                check_in_str=check_in_str,
                check_out_str=check_out_str,
                num_guests=num_guests,
                special_requests=special_requests,
            )
            print(f"\n[SUCCESS] Reservation #{res_info['reservation_id']} confirmed!")
            print(f"Total Amount Due: {format_cents_to_currency(res_info['total_amount_cents'])}")
        except ValueError as err:
            print(f"\n[ERROR] Failed to create reservation: {err}")

    def _list_reservations(self):
        status_filter = self.prompt("Filter by status (Confirmed, Completed, Cancelled, or Enter for All)")
        if status_filter and status_filter not in ("Confirmed", "Completed", "Cancelled"):
            print("Invalid status.")
            return

        reservations = self.service.list_all_reservations(status_filter if status_filter else None)
        if not reservations:
            print("\nNo reservations found.")
            return

        print(f"\n{'ID':<5} {'Guest Name':<22} {'Room':<8} {'Type':<16} {'Check-In':<12} {'Check-Out':<12} {'Total':<12} {'Paid':<12} {'Status'}")
        print("-" * 110)
        for r in reservations:
            total_str = format_cents_to_currency(r["total_amount_cents"])
            paid_str = format_cents_to_currency(r["total_paid_cents"])
            print(f"{r['reservation_id']:<5} {r['guest_name']:<22} {r['room_number']:<8} {r['type_name']:<16} {r['check_in_date']:<12} {r['check_out_date']:<12} {total_str:<12} {paid_str:<12} {r['status']}")

    def _search_reservations(self):
        term = self.prompt("Enter search term (Reservation ID, Guest name, Room number, Status)")
        if not term:
            return
        results = self.service.search_reservations(term)
        if not results:
            print("\nNo reservations found.")
            return

        print(f"\n{'ID':<5} {'Guest Name':<22} {'Room':<8} {'Type':<16} {'Check-In':<12} {'Check-Out':<12} {'Total':<12} {'Status'}")
        print("-" * 95)
        for r in results:
            total_str = format_cents_to_currency(r["total_amount_cents"])
            print(f"{r['reservation_id']:<5} {r['guest_name']:<22} {r['room_number']:<8} {r['type_name']:<16} {r['check_in_date']:<12} {r['check_out_date']:<12} {total_str:<12} {r['status']}")

    def _view_reservation_details(self):
        res_id = self.prompt_int("Enter Reservation ID")
        if not res_id:
            return
        try:
            d = self.service.get_reservation_details(res_id)
        except ValueError as err:
            print(f"[ERROR] {err}")
            return

        self.print_section(f"Reservation Details - #{d['reservation_id']}")
        print(f" Status:               {d['status']}")
        print(f" Guest:                {d['guest_name']} (ID #{d['guest_id']})")
        print(f" Contact:              {d['guest_email']} | {d['guest_phone']}")
        print(f" Room:                 Room {d['room_number']} on Floor {d['floor']} ({d['type_name']})")
        print(f" Dates:                {d['check_in_date']} to {d['check_out_date']} ({d['nights']} nights)")
        print(f" Guests:               {d['num_guests']}")
        print(f" Special Requests:     {d['special_requests']}")
        print(f" Booked On:            {d['created_at']}")
        print("-" * 70)
        print(f" Total Amount:         {format_cents_to_currency(d['total_amount_cents'])}")
        print(f" Total Paid:           {format_cents_to_currency(d['paid_cents'])}")
        if d['refunded_cents'] > 0:
            print(f" Refunded:             {format_cents_to_currency(d['refunded_cents'])}")
        print(f" Outstanding Balance:  {format_cents_to_currency(d['balance_due_cents'])}")

        payments = d["payments"]
        if payments:
            print("\n Payment Transactions:")
            for p in payments:
                amt = format_cents_to_currency(p['amount_cents'])
                ref = p['transaction_reference'] or 'N/A'
                print(f"   * Payment #{p['payment_id']}: {amt} via {p['payment_method']} [{p['status']}] on {p['payment_date']} (Ref: {ref})")
        else:
            print("\n No payment transactions recorded for this reservation.")

    def _cancel_reservation(self):
        res_id = self.prompt_int("Enter Reservation ID to cancel")
        if not res_id:
            return
        try:
            d = self.service.get_reservation_details(res_id)
            if d["status"] == "Cancelled":
                print(f"Reservation #{res_id} is already cancelled.")
                return

            print(f"\nCancelling Reservation #{res_id} for {d['guest_name']} (Room {d['room_number']})")
            if d["paid_cents"] > 0:
                print(f"[!] NOTE: Guest has paid {format_cents_to_currency(d['paid_cents'])}. Refund may be required.")

            confirm = self.prompt("Confirm cancellation? (y/N)")
            if confirm.lower() != "y":
                print("Cancellation aborted.")
                return

            res = self.service.cancel_reservation(res_id)
            print(f"\n[SUCCESS] Reservation #{res_id} has been successfully CANCELLED.")
            if res["refund_needed"]:
                print(f"[ACTION REQUIRED] Issue refund of {format_cents_to_currency(res['net_paid_cents'])} in Payment Management.")
        except ValueError as err:
            print(f"\n[ERROR] {err}")

    # =========================================================================
    # 5. AVAILABLE ROOM SEARCH
    # =========================================================================

    def menu_available_rooms(self):
        self.print_section("Available Room Search")
        check_in = self.prompt("Check-in date (YYYY-MM-DD)")
        check_out = self.prompt("Check-out date (YYYY-MM-DD)")
        guests = self.prompt_int("Number of guests", 1)

        print("\nOptional Room Type Filter:")
        print("  0. Any Room Type")
        for rt in self.service.list_all_room_types():
            print(f"  {rt['room_type_id']}. {rt['type_name']}")

        rt_filter = self.prompt_int("Select Room Type ID (or 0 for all)", 0)
        selected_rt = rt_filter if rt_filter and rt_filter > 0 else None

        try:
            results = self.service.search_available_rooms(check_in, check_out, guests if guests else 1, selected_rt)
        except ValueError as err:
            print(f"\n[ERROR] {err}")
            return

        if not results:
            print(f"\n[!] No rooms available matching your criteria.")
            return

        print(f"\nAvailable Rooms for {check_in} to {check_out} ({results[0]['nights']} nights):")
        print(f"{'Room':<8} {'Type':<18} {'Floor':<7} {'Capacity':<10} {'Price/Night':<14} {'Total Stay Price'}")
        print("-" * 80)
        for r in results:
            p_night = format_cents_to_currency(r["base_price_cents"])
            p_total = format_cents_to_currency(r["stay_total_cents"])
            print(f"{r['room_number']:<8} {r['type_name']:<18} {r['floor']:<7} {r['max_occupancy']:<10} {p_night:<14} {p_total}")

    # =========================================================================
    # 6. PAYMENT MANAGEMENT
    # =========================================================================

    def menu_payments(self):
        while True:
            self.print_section("Payment Management")
            print(" 1. Add Payment for Reservation")
            print(" 2. List All Payments")
            print(" 3. Search Payment (by Payment ID or Reservation ID)")
            print(" 4. Update Payment Status (e.g. mark Refunded)")
            print(" 0. Back to Main Menu")

            choice = self.prompt("Select an option (0-4)")
            if choice == "1":
                self._add_payment()
            elif choice == "2":
                self._list_payments()
            elif choice == "3":
                self._search_payment()
            elif choice == "4":
                self._update_payment_status()
            elif choice == "0":
                break
            else:
                print("Invalid option.")

    def _add_payment(self):
        print("\n--- Add Payment ---")
        res_id = self.prompt_int("Enter Reservation ID")
        if not res_id:
            return

        try:
            d = self.service.get_reservation_details(res_id)
        except ValueError as err:
            print(f"[ERROR] {err}")
            return

        print(f"\nReservation #{res_id} - Guest: {d['guest_name']} (Room {d['room_number']})")
        print(f"Total Amount:        {format_cents_to_currency(d['total_amount_cents'])}")
        print(f"Total Paid:          {format_cents_to_currency(d['paid_cents'])}")
        print(f"Outstanding Balance: {format_cents_to_currency(d['balance_due_cents'])}")

        if d["balance_due_cents"] <= 0:
            print("[INFO] This reservation has no outstanding balance.")
            return

        default_amount_str = f"{d['balance_due_cents'] / 100:.2f}"
        amount_input = self.prompt("Payment amount", default_amount_str)

        print("\nSelect Payment Method:")
        print(" 1. Cash")
        print(" 2. Credit Card")
        print(" 3. Debit Card")
        print(" 4. Bank Transfer")
        print(" 5. Online")
        m_choice = self.prompt("Payment method (1-5)", "2")
        method_map = {
            "1": "Cash",
            "2": "Credit Card",
            "3": "Debit Card",
            "4": "Bank Transfer",
            "5": "Online",
        }
        method = method_map.get(m_choice, "Credit Card")

        try:
            amount_cents = parse_currency_to_cents(amount_input)
            payment_id = self.service.process_payment(res_id, amount_cents, method)
            print(f"\n[SUCCESS] Payment #{payment_id} of {format_cents_to_currency(amount_cents)} successfully recorded via {method}.")
        except ValueError as err:
            print(f"\n[ERROR] {err}")

    def _list_payments(self):
        payments = self.service.list_all_payments()
        if not payments:
            print("\nNo payments found.")
            return

        print(f"\n{'ID':<5} {'Res #':<6} {'Guest':<22} {'Room':<8} {'Amount':<12} {'Method':<16} {'Status':<10} {'Date'}")
        print("-" * 95)
        for p in payments:
            amt = format_cents_to_currency(p["amount_cents"])
            print(f"{p['payment_id']:<5} {p['reservation_id']:<6} {p['guest_name']:<22} {p['room_number']:<8} {amt:<12} {p['payment_method']:<16} {p['status']:<10} {p['payment_date']}")

    def _search_payment(self):
        search_id = self.prompt_int("Enter Payment ID or Reservation ID")
        if not search_id:
            return

        # Check as payment ID first
        try:
            p = self.service.get_payment(search_id)
            amt = format_cents_to_currency(p["amount_cents"])
            print(f"\nFound Payment #{p['payment_id']}:")
            print(f"  Reservation ID: {p['reservation_id']} ({p['guest_name']})")
            print(f"  Amount:         {amt}")
            print(f"  Method:         {p['payment_method']}")
            print(f"  Status:         {p['status']}")
            print(f"  Date:           {p['payment_date']}")
            print(f"  Reference:      {p['transaction_reference'] or 'N/A'}")
            return
        except ValueError:
            pass

        # Try as reservation ID
        try:
            details = self.service.get_reservation_details(search_id)
            print(f"\nPayments for Reservation #{search_id} ({details['guest_name']}):")
            for p in details["payments"]:
                amt = format_cents_to_currency(p["amount_cents"])
                print(f"  Payment #{p['payment_id']}: {amt} via {p['payment_method']} [{p['status']}] on {p['payment_date']}")
        except ValueError:
            print(f"\nNo payment or reservation found matching #{search_id}.")

    def _update_payment_status(self):
        payment_id = self.prompt_int("Enter Payment ID to update")
        if not payment_id:
            return
        try:
            p = self.service.get_payment(payment_id)
            print(f"Payment #{payment_id} current status: {p['status']} ({format_cents_to_currency(p['amount_cents'])})")
            new_status = self.prompt("Enter new status (Paid, Pending, Refunded)")
            if not new_status:
                return
            self.service.update_payment_status(payment_id, new_status)
            print(f"\n[SUCCESS] Payment #{payment_id} status updated to '{new_status}'.")
        except ValueError as err:
            print(f"\n[ERROR] {err}")

    # =========================================================================
    # 7. REPORTS AND STATISTICS
    # =========================================================================

    def menu_reports(self):
        self.print_header("Reports & Business Intelligence")
        reports = self.service.get_reports()
        gen = reports["general"]

        print("\n--- GENERAL OPERATIONAL METRICS ---")
        print(f" Total Registered Guests:            {gen['total_guests']}")
        print(f" Total Rooms:                       {gen['total_rooms']}")
        print(f"   * Operational Available:         {gen['available_rooms']}")
        print(f"   * Under Maintenance:             {gen['maintenance_rooms']}")
        print(f"   * Inactive:                      {gen['inactive_rooms']}")
        print("-" * 50)
        print(f" Total Reservations:                {gen['total_reservations']}")
        print(f"   * Confirmed (Active):            {gen['confirmed_reservations']}")
        print(f"   * Completed (Past Stays):        {gen['completed_reservations']}")
        print(f"   * Cancelled:                     {gen['cancelled_reservations']}")
        print("-" * 50)
        print(f" Total Paid Revenue:                {format_cents_to_currency(gen['total_paid_cents'])}")
        print(f" Total Refunded:                    {format_cents_to_currency(gen['total_refunded_cents'])}")
        print(f" Net Revenue:                       {format_cents_to_currency(gen['total_paid_cents'] - gen['total_refunded_cents'])}")
        print(f" Outstanding Reservation Balances:  {format_cents_to_currency(gen['outstanding_cents'])}")

        print("\n--- ROOM TYPE POPULARITY & REVENUE ---")
        print(f"{'Room Type':<20} {'Nightly Rate':<15} {'Total Bookings':<16} {'Total Revenue'}")
        print("-" * 65)
        for rt in reports["room_types"]:
            rate = format_cents_to_currency(rt["base_price_per_night_cents"])
            rev = format_cents_to_currency(rt["total_revenue_cents"])
            print(f"{rt['type_name']:<20} {rate:<15} {rt['booking_count']:<16} {rev}")

        self.prompt("\nPress Enter to return to main menu")
