# Hotel Reservation Management System - Entity Relationship Diagram

This document contains the visual ER diagram and structural overview for the Hotel Reservation Management System.

## 1. Mermaid ER Diagram

```mermaid
erDiagram
    Guests ||--o{ Reservations : "places"
    RoomTypes ||--o{ Rooms : "categorizes"
    Rooms ||--o{ Reservations : "assigned to"
    Reservations ||--o{ Payments : "billed for"

    Guests {
        INTEGER guest_id PK "AUTOINCREMENT"
        TEXT first_name "NOT NULL"
        TEXT last_name "NOT NULL"
        TEXT email "NOT NULL, UNIQUE"
        TEXT phone "NOT NULL"
        TEXT address "NULLABLE"
        TEXT created_at "DEFAULT (DATETIME('now'))"
    }

    RoomTypes {
        INTEGER room_type_id PK "AUTOINCREMENT"
        TEXT type_name "NOT NULL, UNIQUE"
        TEXT description "NULLABLE"
        INTEGER base_price_per_night_cents "NOT NULL, > 0"
        INTEGER max_occupancy "NOT NULL, >= 1"
    }

    Rooms {
        INTEGER room_id PK "AUTOINCREMENT"
        TEXT room_number "NOT NULL, UNIQUE"
        INTEGER room_type_id FK "NOT NULL"
        INTEGER floor "NOT NULL, >= 0"
        TEXT status "CHECK (Available, Maintenance, Inactive)"
        TEXT created_at "DEFAULT (DATETIME('now'))"
    }

    Reservations {
        INTEGER reservation_id PK "AUTOINCREMENT"
        INTEGER guest_id FK "NOT NULL"
        INTEGER room_id FK "NOT NULL"
        TEXT check_in_date "NOT NULL, YYYY-MM-DD"
        TEXT check_out_date "NOT NULL, YYYY-MM-DD > check_in"
        INTEGER num_guests "NOT NULL, >= 1"
        INTEGER total_amount_cents "NOT NULL, >= 0"
        TEXT status "CHECK (Confirmed, Cancelled, Completed)"
        TEXT special_requests "NULLABLE"
        TEXT created_at "DEFAULT (DATETIME('now'))"
        TEXT updated_at "DEFAULT (DATETIME('now'))"
    }

    Payments {
        INTEGER payment_id PK "AUTOINCREMENT"
        INTEGER reservation_id FK "NOT NULL"
        INTEGER amount_cents "NOT NULL, > 0"
        TEXT payment_date "DEFAULT (DATETIME('now'))"
        TEXT payment_method "CHECK (Credit Card, Cash, etc.)"
        TEXT status "CHECK (Paid, Pending, Refunded)"
        TEXT transaction_reference "UNIQUE"
    }
```

---

## 2. Entity Explanations

1. **`Guests`**:
   - Represents the customers who reserve rooms.
   - Primary key: `guest_id`.
   - Stores name, email, phone, and address without storing sensitive government IDs.

2. **`RoomTypes`**:
   - Classifies rooms into standard categories (e.g. Single, Double, Suite, Deluxe).
   - Holds the nightly rate in cents (`base_price_per_night_cents`) and capacity (`max_occupancy`).

3. **`Rooms`**:
   - Represents the physical rooms in the hotel.
   - Tied to a `RoomType` via foreign key (`room_type_id`).
   - Tracks operational status (`Available`, `Maintenance`, `Inactive`).

4. **`Reservations`**:
   - Core transactional entity linking a `Guest` to a `Room` for a defined time window (`check_in_date` to `check_out_date`).
   - Tracks guest headcount (`num_guests`) and financial total in cents (`total_amount_cents`).
   - Reservation lifecycle: `Confirmed` -> `Completed` or `Cancelled`.

5. **`Payments`**:
   - Tracks financial transaction records for reservations in cents (`amount_cents`).
   - Supports multiple payments or refunds per reservation.
   - Tied to `Reservations` via `ON DELETE RESTRICT` for audit and financial integrity.

---

## 3. Relationships and Cardinality Matrix

| Entity 1 | Relationship | Entity 2 | Cardinality | Delete Rule | Update Rule | Explanation |
| :--- | :---: | :--- | :---: | :---: | :---: | :--- |
| **RoomTypes** | 1 to Many | **Rooms** | `1 : 0..*` | `RESTRICT` | `CASCADE` | A room type categorizes zero or many physical rooms. |
| **Guests** | 1 to Many | **Reservations** | `1 : 0..*` | `RESTRICT` | `CASCADE` | A guest can have multiple reservations over time. |
| **Rooms** | 1 to Many | **Reservations** | `1 : 0..*` | `RESTRICT` | `CASCADE` | A physical room can be booked across multiple distinct, non-overlapping periods. |
| **Reservations** | 1 to Many | **Payments** | `1 : 0..*` | `RESTRICT` | `CASCADE` | Preserves financial audit trails: payments cannot be orphaned or deleted via cascade. |

---

## 4. Key Integrity & Conflict Rules

- **Payment Data Integrity**:
  - `ON DELETE RESTRICT` on `Payments(reservation_id)`.
  - Reservations must be cancelled (`status = 'Cancelled'`), not deleted.
- **Strict Date Validation**:
  - `check_out_date > check_in_date`.
  - Date format checked via `GLOB` and verified against `strftime('%Y-%m-%d', date) = date` to reject impossible dates like `2026-02-30`.
- **Operational Status vs. Date Availability**:
  - Operational status (`Rooms.status`) must be `'Available'`. Rooms in `'Maintenance'` or `'Inactive'` are rejected immediately by triggers.
  - Active reservation overlap prevention trigger checks if another active booking exists on the same room where `check_in_date < NEW.check_out_date AND check_out_date > NEW.check_in_date`.
- **Occupancy Limit**:
  - Triggers reject reservations where `num_guests > RoomTypes.max_occupancy`.
