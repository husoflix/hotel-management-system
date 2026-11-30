# Hotel Reservation Management System - Database Design Specification

## 1. Overview and Architecture Principles

This document defines the relational database architecture for the **Hotel Reservation Management System**.
The database is built on **SQLite 3**, using Python's standard `sqlite3` library.

### Key Architecture Decisions
1. **Foreign Key Enforcement**:
   SQLite requires foreign key constraint checks to be explicitly enabled on every connection:
   ```sql
   PRAGMA foreign_keys = ON;
   ```
2. **Integer-Based Monetary Storage (Cents / Kuruş)**:
   - To avoid IEEE 754 floating-point rounding errors (e.g., `0.1 + 0.2 = 0.30000000000000004`), all financial figures are stored as **`INTEGER`** representing the smallest currency unit (cents/kuruş).
   - Example: `$129.50` is stored as `12950`.
   - *Calculations*: Performed strictly using integer arithmetic in Python or SQL.
   - *Display Formatting*: Converted at presentation time (Console or Tkinter GUI) using `f"${cents / 100:.2f}"` or string formatting.
3. **Strict Date Handling & Calendar Validation**:
   - Dates are formatted as ISO-8601 strings (`YYYY-MM-DD`).
   - SQLite `CHECK` constraints verify both syntax pattern and calendar validity using `DATE()` and `strftime()`.
   - Python code performs pre-validation using `datetime.date.fromisoformat()`.
4. **Operational Status vs. Date-Based Availability**:
   - **Operational Status (`Rooms.status`)**: Administrative physical state (`Available`, `Maintenance`, `Inactive`). Rooms in `Maintenance` or `Inactive` are physically out of service and cannot be booked under any circumstances.
   - **Reservation Availability**: Dynamic, calendar-dependent condition calculated by querying whether any active reservation (`status != 'Cancelled'`) overlaps a target $[check\_in, check\_out)$ date window.
5. **Audit Integrity & Soft Cancellation**:
   - Payments are tied to reservations with `ON DELETE RESTRICT`. Payment records must never be orphaned or deleted via cascade.
   - Reservations are cancelled by transitioning `status` to `'Cancelled'`, never deleted, preserving financial records and guest history.
6. **Data Minimization (GDPR/Academic Scope)**:
   - Personal identification numbers (passports, national IDs) are excluded from the design. Only essential contact details (`first_name`, `last_name`, `email`, `phone`, `address`) are stored.

---

## 2. Table Specifications

### 2.1 `Guests` Table
Stores contact information for hotel guests without unnecessary personal identifiers.

```sql
CREATE TABLE Guests (
    guest_id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    phone TEXT NOT NULL,
    address TEXT,
    created_at TEXT NOT NULL DEFAULT (DATETIME('now', 'localtime')),
    CONSTRAINT chk_guest_first_name CHECK (LENGTH(TRIM(first_name)) > 0),
    CONSTRAINT chk_guest_last_name CHECK (LENGTH(TRIM(last_name)) > 0),
    CONSTRAINT chk_guest_email_format CHECK (email LIKE '%_@__%.__%'),
    CONSTRAINT chk_guest_phone_not_empty CHECK (LENGTH(TRIM(phone)) >= 7)
);
```

- **Primary Key**: `guest_id`.
- **Integrity**: `email` is strictly `UNIQUE`. Name and phone fields reject empty/whitespace-only input.

---

### 2.2 `RoomTypes` Table
Defines room categories, capacity limits, and pricing.

```sql
CREATE TABLE RoomTypes (
    room_type_id INTEGER PRIMARY KEY AUTOINCREMENT,
    type_name TEXT NOT NULL UNIQUE,
    description TEXT,
    base_price_per_night_cents INTEGER NOT NULL,
    max_occupancy INTEGER NOT NULL DEFAULT 1,
    CONSTRAINT chk_room_type_name CHECK (LENGTH(TRIM(type_name)) > 0),
    CONSTRAINT chk_base_price_cents CHECK (base_price_per_night_cents > 0),
    CONSTRAINT chk_max_occupancy CHECK (max_occupancy >= 1)
);
```

- **Primary Key**: `room_type_id`.
- **Integrity**:
  - `base_price_per_night_cents`: Positive integer representing the nightly rate in cents (e.g. 15000 = $150.00).
  - `max_occupancy`: Positive integer &ge; 1.

---

### 2.3 `Rooms` Table
Represents physical rooms and their operational availability status.

```sql
CREATE TABLE Rooms (
    room_id INTEGER PRIMARY KEY AUTOINCREMENT,
    room_number TEXT NOT NULL UNIQUE,
    room_type_id INTEGER NOT NULL,
    floor INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'Available',
    created_at TEXT NOT NULL DEFAULT (DATETIME('now', 'localtime')),
    FOREIGN KEY (room_type_id) REFERENCES RoomTypes(room_type_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CONSTRAINT chk_room_number CHECK (LENGTH(TRIM(room_number)) > 0),
    CONSTRAINT chk_room_floor CHECK (floor >= 0),
    CONSTRAINT chk_room_status CHECK (status IN ('Available', 'Maintenance', 'Inactive'))
);
```

- **Primary Key**: `room_id`.
- **Foreign Key**: `room_type_id` references `RoomTypes(room_type_id)`.
  - `ON UPDATE CASCADE`: Cascades type ID updates.
  - `ON DELETE RESTRICT`: Prevents deleting a room type currently assigned to physical rooms.
- **Operational Statuses**:
  - `'Available'`: Room is operational and ready to accept bookings if no date conflicts exist.
  - `'Maintenance'`: Room is under repair or cleaning; blocked from all bookings.
  - `'Inactive'`: Room is decommissioned; blocked from all bookings.

---

### 2.4 `Reservations` Table
Tracks bookings, date intervals, guest count, and statuses.

```sql
CREATE TABLE Reservations (
    reservation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    guest_id INTEGER NOT NULL,
    room_id INTEGER NOT NULL,
    check_in_date TEXT NOT NULL,
    check_out_date TEXT NOT NULL,
    num_guests INTEGER NOT NULL DEFAULT 1,
    total_amount_cents INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'Confirmed',
    special_requests TEXT,
    created_at TEXT NOT NULL DEFAULT (DATETIME('now', 'localtime')),
    updated_at TEXT NOT NULL DEFAULT (DATETIME('now', 'localtime')),
    FOREIGN KEY (guest_id) REFERENCES Guests(guest_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    FOREIGN KEY (room_id) REFERENCES Rooms(room_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    -- Date order validation
    CONSTRAINT chk_res_date_order CHECK (check_out_date > check_in_date),
    -- Calendar date validation (ensures valid YYYY-MM-DD that round-trips through SQLite's DATE function)
    CONSTRAINT chk_res_check_in_date CHECK (
        check_in_date GLOB '[0-9][0-9][0-9][0-9]-[0-1][0-9]-[0-3][0-9]' AND
        DATE(check_in_date) IS NOT NULL AND
        strftime('%Y-%m-%d', check_in_date) = check_in_date
    ),
    CONSTRAINT chk_res_check_out_date CHECK (
        check_out_date GLOB '[0-9][0-9][0-9][0-9]-[0-1][0-9]-[0-3][0-9]' AND
        DATE(check_out_date) IS NOT NULL AND
        strftime('%Y-%m-%d', check_out_date) = check_out_date
    ),
    CONSTRAINT chk_res_num_guests CHECK (num_guests >= 1),
    CONSTRAINT chk_res_total_amount_cents CHECK (total_amount_cents >= 0),
    CONSTRAINT chk_res_status CHECK (status IN ('Confirmed', 'Cancelled', 'Completed'))
);
```

- **Primary Key**: `reservation_id`.
- **Foreign Keys**:
  - `guest_id` references `Guests(guest_id)` (`ON DELETE RESTRICT`).
  - `room_id` references `Rooms(room_id)` (`ON DELETE RESTRICT`).
- **Statuses**:
  - `'Confirmed'`: Active reservation; locks the room for the specified dates.
  - `'Cancelled'`: Reservation cancelled; room dates become available again.
  - `'Completed'`: Guest completed their stay; preserves history and payment records.

---

### 2.5 `Payments` Table
Stores financial transactions associated with reservations.

```sql
CREATE TABLE Payments (
    payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    reservation_id INTEGER NOT NULL,
    amount_cents INTEGER NOT NULL,
    payment_date TEXT NOT NULL DEFAULT (DATETIME('now', 'localtime')),
    payment_method TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Paid',
    transaction_reference TEXT UNIQUE,
    FOREIGN KEY (reservation_id) REFERENCES Reservations(reservation_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CONSTRAINT chk_payment_amount_cents CHECK (amount_cents > 0),
    CONSTRAINT chk_payment_method CHECK (payment_method IN ('Credit Card', 'Debit Card', 'Cash', 'Bank Transfer', 'Online')),
    CONSTRAINT chk_payment_status CHECK (status IN ('Paid', 'Pending', 'Refunded'))
);
```

- **Primary Key**: `payment_id`.
- **Foreign Key**: `reservation_id` references `Reservations(reservation_id)` with **`ON DELETE RESTRICT`**.
  - **Payment Data Integrity Rationale**: In accounting and hotel management, financial transaction logs must never be deleted implicitly or cascaded. Attempting to delete a reservation with existing payment records is blocked by the database engine. If a reservation is aborted, the reservation must be marked `'Cancelled'` and a compensating refund payment record created with status `'Refunded'`.

---

## 3. Relationships and Cardinalities

| Parent Table | Child Table | Relationship | Cardinality | Delete Action | Update Action | Business Rule |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **RoomTypes** | **Rooms** | One-to-Many | `1 : 0..*` | `RESTRICT` | `CASCADE` | A room type cannot be deleted if rooms are assigned to it. |
| **Guests** | **Reservations** | One-to-Many | `1 : 0..*` | `RESTRICT` | `CASCADE` | A guest record cannot be deleted if they have any reservation history. |
| **Rooms** | **Reservations** | One-to-Many | `1 : 0..*` | `RESTRICT` | `CASCADE` | A physical room cannot be deleted if reservations reference it. |
| **Reservations** | **Payments** | One-to-Many | `1 : 0..*` | `RESTRICT` | `CASCADE` | Financial transaction audit trail: payment records cannot be orphaned or cascade-deleted. |

---

## 4. Reservation Triggers & Overlap Prevention

### Overlap Condition
Two bookings for the same room with intervals $[A_{in}, A_{out}]$ and $[B_{in}, B_{out}]$ collide if:
$$A_{in} < B_{out} \quad \text{AND} \quad A_{out} > B_{in}$$

Only **active** reservations (`status != 'Cancelled'`) constitute an overlap collision.

### 4.1 INSERT Trigger
Enforces four critical rules before inserting any new reservation:
1. Operational status of the room must be `'Available'`.
2. The number of guests must not exceed the room type's `max_occupancy`.
3. No active reservation (`status != 'Cancelled'`) may overlap the requested dates for the same room.

```sql
CREATE TRIGGER trg_reservations_before_insert
BEFORE INSERT ON Reservations
FOR EACH ROW
BEGIN
    -- 1. Ensure room is in 'Available' operational status
    SELECT RAISE(ABORT, 'Cannot reserve room: Room is in Maintenance or Inactive.')
    WHERE (SELECT status FROM Rooms WHERE room_id = NEW.room_id) != 'Available';

    -- 2. Enforce maximum room occupancy
    SELECT RAISE(ABORT, 'Guest count exceeds maximum occupancy for this room type.')
    WHERE NEW.num_guests > (
        SELECT rt.max_occupancy
        FROM Rooms r
        JOIN RoomTypes rt ON r.room_type_id = rt.room_type_id
        WHERE r.room_id = NEW.room_id
    );

    -- 3. Prevent overlapping active reservations for the same room
    SELECT RAISE(ABORT, 'Room is already reserved for the selected dates.')
    WHERE NEW.status != 'Cancelled'
      AND EXISTS (
          SELECT 1
          FROM Reservations
          WHERE room_id = NEW.room_id
            AND status != 'Cancelled'
            AND check_in_date < NEW.check_out_date
            AND check_out_date > NEW.check_in_date
      );
END;
```

### 4.2 UPDATE Trigger
Enforces the same integrity checks when updating an existing reservation, explicitly **excluding** the current reservation row (`reservation_id != NEW.reservation_id`):

```sql
CREATE TRIGGER trg_reservations_before_update
BEFORE UPDATE OF room_id, check_in_date, check_out_date, num_guests, status ON Reservations
FOR EACH ROW
BEGIN
    -- 1. Ensure room is in 'Available' operational status
    SELECT RAISE(ABORT, 'Cannot assign room: Room is in Maintenance or Inactive.')
    WHERE (SELECT status FROM Rooms WHERE room_id = NEW.room_id) != 'Available';

    -- 2. Enforce maximum room occupancy
    SELECT RAISE(ABORT, 'Guest count exceeds maximum occupancy for this room type.')
    WHERE NEW.num_guests > (
        SELECT rt.max_occupancy
        FROM Rooms r
        JOIN RoomTypes rt ON r.room_type_id = rt.room_type_id
        WHERE r.room_id = NEW.room_id
    );

    -- 3. Prevent overlapping active reservations (excluding current reservation)
    SELECT RAISE(ABORT, 'Room is already reserved for the selected dates.')
    WHERE NEW.status != 'Cancelled'
      AND EXISTS (
          SELECT 1
          FROM Reservations
          WHERE room_id = NEW.room_id
            AND reservation_id != NEW.reservation_id
            AND status != 'Cancelled'
            AND check_in_date < NEW.check_out_date
            AND check_out_date > NEW.check_in_date
      );
END;
```

---

## 5. Date Validation Architecture

Validation is implemented across both tiers:

### 5.1 Database Tier (Constraints & Engine Checks)
1. **Format & Calendar Validity**:
   - `GLOB '[0-9][0-9][0-9][0-9]-[0-1][0-9]-[0-3][0-9]'` checks syntax pattern.
   - `DATE(check_in_date) IS NOT NULL` passes through SQLite's internal date calculator.
   - `strftime('%Y-%m-%d', check_in_date) = check_in_date` verifies that invalid dates (e.g. `2026-02-31` or `2026-04-31`) are rejected, because SQLite normalizes invalid calendar days to legitimate dates (`2026-03-03`), causing the equality check to fail.
2. **Interval Order**:
   - `CHECK (check_out_date > check_in_date)` ensures stays are at least 1 day and check-out is strictly after check-in.

### 5.2 Application Tier (Python `datetime`)
Before queries are submitted, input strings are parsed via Python:
```python
from datetime import date

def validate_dates(check_in_str: str, check_out_str: str) -> tuple[date, date]:
    try:
        check_in = date.fromisoformat(check_in_str)
        check_out = date.fromisoformat(check_out_str)
    except ValueError as exc:
        raise ValueError("Invalid calendar date format. Use YYYY-MM-DD.") from exc

    if check_out <= check_in:
        raise ValueError("Check-out date must be strictly later than check-in date.")

    return check_in, check_out
```

---

## 6. Monetary Storage & Arithmetic

1. **Storage Unit**: Smallest denomination (cents/kuruş) as `INTEGER`.
2. **Benefits**:
   - Immune to IEEE 754 precision issues (e.g. `$19.99 * 3` doesn't yield `$59.970000000000006`).
   - SQLite `INTEGER` stores 64-bit signed values, supporting transactions up to $92 quadrillion cents.
3. **Python Helper Utilities**:
   ```python
   def cents_to_display(cents: int, currency_symbol: str = "$") -> str:
       return f"{currency_symbol}{cents / 100:.2f}"

   def dollars_to_cents(dollars_str: str) -> int:
       from decimal import Decimal
       return int(Decimal(dollars_str) * 100)
   ```

---

## 7. Performance Indexes

```sql
CREATE INDEX idx_guests_email ON Guests(email);
CREATE INDEX idx_rooms_operational ON Rooms(status, room_type_id);
CREATE INDEX idx_reservations_active_range ON Reservations(room_id, status, check_in_date, check_out_date);
CREATE INDEX idx_reservations_guest ON Reservations(guest_id);
CREATE INDEX idx_payments_reservation ON Payments(reservation_id);
```

---

## 8. Tkinter GUI Compatibility Plan

1. **Data Binding**:
   - `ttk.Combobox` holds formatted labels (e.g., `Room 101 (Deluxe - $120.00/night)`), mapping directly to numeric primary keys (`room_id`).
2. **Error Translation**:
   - SQLite constraint violations and trigger aborts raise `sqlite3.IntegrityError` in Python. The application extracts the custom message (e.g. `'Room is already reserved for the selected dates.'`) and presents it to the user via `messagebox.showerror("Reservation Error", str(e))`.
3. **Date Entry**:
   - Accepts standard `YYYY-MM-DD` inputs compatible with calendar widgets or masked entry boxes.
