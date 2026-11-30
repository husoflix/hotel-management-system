# Hotel Reservation Management System

A university software engineering project implementing a complete, relational database-driven **Hotel Reservation Management System** built with **Python 3** and **SQLite 3**.

---

## 1. Project Overview

The Hotel Reservation Management System provides an end-to-end solution for managing guests, room types, physical rooms, reservations, payments, and financial reporting.

- **Part 1 (Current)**: Modular Console (CLI) Application with full business logic, parameterized SQL operations, and database integrity enforcement.
- **Part 2 (Planned)**: Desktop Graphical User Interface (GUI) built on Tkinter, reusing the same data and service layers.

### Technology Stack
- **Language**: Python 3.9+ (Standard Library)
- **Database**: SQLite 3.51+
- **Driver**: Python built-in `sqlite3` module
- **Testing**: Python built-in `unittest` framework

---

## 2. Architecture & Design Principles

The application is structured into clearly separated layers:

```
sql/
├── database/
│   ├── hotel.db            # SQLite database file
│   ├── init_db.py          # Database initialization and connection factory
│   ├── schema.sql          # DDL: 5 core tables, constraints, indexes & triggers
│   └── seed.sql            # Sample data (12 guests, 4 room types, 16 rooms, etc.)
├── docs/
│   ├── database_design.md  # Detailed technical specifications
│   └── er_diagram.md       # Mermaid ER diagram and relationship matrix
├── src/
│   ├── __init__.py
│   ├── repository.py       # Data Access Layer (parameterized SQL CRUD operations)
│   ├── services.py         # Business Logic Layer (validations, pricing, occupancy)
│   └── cli.py              # User Interface Layer (menus, prompts, tables)
├── tests/
│   ├── database_tests.py   # Schema & database rule tests (16 tests)
│   └── app_tests.py        # Service & application layer tests (16 tests)
├── main.py                 # Application entry point
└── README.md               # Project documentation
```

### Key Database Decisions
1. **Integer-Based Currency (Cents / Kuruş)**:
   - Stored as `INTEGER` to completely eliminate IEEE 754 floating-point inaccuracies.
   - Example: `$120.00` is stored as `12000` cents and formatted dynamically.
2. **Foreign Key Enforcement**:
   - Explicitly enabled via `PRAGMA foreign_keys = ON;` on every connection.
   - Uses `ON DELETE RESTRICT` for guests, rooms, and payments to guarantee audit and financial record preservation.
3. **Trigger-Based Concurrency & Overlap Prevention**:
   - `trg_reservations_before_insert` & `trg_reservations_before_update` prevent any overlapping bookings for the same room across active (`Confirmed`, `Completed`) reservations.
   - Cancelled reservations are ignored during overlap scans, instantly freeing rooms for rebooking.
   - Prevents reserving rooms marked as `Maintenance` or `Inactive`.
   - Rejects bookings exceeding a room type's `max_occupancy`.
4. **Strict Calendar Date Validation**:
   - Enforces `check_out_date > check_in_date` and valid calendar dates (rejects impossible dates like Feb 30).
5. **Idempotent Initialization**:
   - Starting the application checks for existing tables and preserves existing data without duplication.

---

## 3. Features

### 1. Guest Management
- Register new guests with email, phone, and name validation.
- Search guests by ID, first name, last name, email, or phone.
- Update contact information.
- Delete guest records (restricted if reservation history exists).

### 2. Room Management
- Register physical rooms assigned to room types and floors.
- Search and list rooms with live prices, floor numbers, and capacities.
- Change operational statuses (`Available`, `Maintenance`, `Inactive`).
- Delete unused rooms (restricted if reservations exist).

### 3. Room Type Management
- Add, update, and list room categories (Single, Double, Deluxe Suite, Family Suite).
- Manage base nightly rates and maximum occupancy caps.

### 4. Reservation Management
- **Interactive 10-Step Booking Wizard**:
  1. Select an existing guest (or search).
  2. Input check-in date (`YYYY-MM-DD`).
  3. Input check-out date (`YYYY-MM-DD`).
  4. Input number of guests.
  5. Search live available rooms matching capacity and dates.
  6. Select desired room.
  7. Automatically calculate nights and total amount.
  8. Display complete reservation summary.
  9. Prompt user confirmation.
  10. Atomically insert reservation.
- List all reservations or filter by status (`Confirmed`, `Completed`, `Cancelled`).
- View comprehensive reservation details (guest info, room details, payment history, outstanding balance).
- Cancel reservations (frees the room while preserving financial audit records).

### 5. Available Room Search
- Search rooms dynamically for any target date range and party size.
- Filters out occupied rooms, rooms in maintenance, and inactive rooms.
- Displays calculated stay price for the exact duration.

### 6. Payment Management
- Record payments across payment methods (`Cash`, `Credit Card`, `Debit Card`, `Bank Transfer`, `Online`).
- Full support for partial payments.
- **Overpayment Prevention**: Rejects payment amounts exceeding the reservation's outstanding balance.
- Simulates secure transaction reference codes (`TXN-YYYYMMDDHHMMSS-XXXXXX`).
- Update payment status (e.g. mark as `Refunded` on cancellation).

### 7. Reports and Business Intelligence
- Real-time SQL aggregations using `COUNT`, `SUM`, and `GROUP BY`:
  - Total registered guests.
  - Room occupancy breakdown (Available, Maintenance, Inactive).
  - Reservation metrics (Confirmed, Completed, Cancelled).
  - Financial summary: Total paid revenue, refunded amounts, net revenue, and outstanding receivables.
  - Room type popularity ranking with booking counts and gross revenue.

---

## 4. Installation & Requirements

### Prerequisites
- Python 3.9+ installed
- SQLite 3.35+ (bundled with standard Python installations)

No external third-party dependencies are required. All features rely strictly on Python's standard library (`sqlite3`, `datetime`, `re`, `uuid`, `unittest`).

---

## 5. Running the Application

### Start the Console Application
From the project root directory:

```bash
python3 main.py
```

On first run, the database will be created and seeded automatically at `database/hotel.db`.

---

## 6. Running the Automated Test Suites

The project includes 32 automated tests covering schema integrity, triggers, CRUD operations, and business logic:

### Run All Tests:
```bash
python3 -m unittest discover -s tests -p "*_tests.py" -v
```

### Run Specific Test Suites:
- **Database & Schema Tests**:
  ```bash
  python3 -m unittest tests/database_tests.py -v
  ```
- **Application & Service Tests**:
  ```bash
  python3 -m unittest tests/app_tests.py -v
  ```

---

## 7. Example Usage Walkthrough

### Example 1: Creating a New Reservation
1. Launch `python3 main.py`.
2. Enter `4` (Reservation Management) &rarr; `1` (Create New Reservation).
3. Search for guest: enter `Alice` &rarr; select Guest ID `1`.
4. Enter Check-in: `2026-12-15`.
5. Enter Check-out: `2026-12-18` (3 nights).
6. Enter Guests: `1`.
7. The system lists available rooms matching capacity and dates.
8. Select Room ID `2` (Room 102 - Single Room @ $75.00/night).
9. The summary calculates: 3 nights &times; $75.00 = **$225.00**.
10. Confirm with `y`. The reservation is created with status `Confirmed`.

### Example 2: Making a Payment
1. Select `6` (Payment Management) &rarr; `1` (Add Payment).
2. Enter Reservation ID.
3. System displays total amount and current outstanding balance.
4. Enter partial payment amount (e.g., `100.00`).
5. Choose payment method `2` (Credit Card).
6. Payment is recorded and remaining balance updates to `$125.00`.
