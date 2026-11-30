# Hotel Reservation Management System — Term Project (Part 1)

## 1. Project Information
- **Topic:** Hotel Reservation Management
- **Programming Language:** Python 3
- **RDBMS:** SQLite (`sqlite3` standard connector)

## 2. Purpose and Main Operations
This application manages hotel room reservations, guest records, room categories, and payment transactions using a relational SQLite database.

**Main Operations:**
1. **View Data (`SELECT` & `JOIN`):** List rooms with their categories/prices, list guests, and list reservations with payment totals.
2. **Parameterized Search (`SELECT ... WHERE`):** Search reservations by guest name and find available rooms for a given date range and guest count.
3. **Data Modification (`INSERT`, `UPDATE`, `DELETE`):**
   - Add new guests (`INSERT`)
   - Create reservations and record payments (`INSERT`)
   - Update or cancel reservation statuses (`UPDATE`)
   - Delete guest records (`DELETE` — enforces `FOREIGN KEY` restrictions)
4. **Error Handling & Resource Cleanup:** Handles `sqlite3.Error` exceptions with transaction rollback and safely closes the database connection on exit.

## 3. Database Tables (5 Related Tables)
- **`Guests`** (`guest_id` PK) — Stores guest contact details.
- **`RoomTypes`** (`room_type_id` PK) — Defines room categories, nightly rates, and max occupancy.
- **`Rooms`** (`room_id` PK, `room_type_id` FK) — Physical hotel rooms and operational status (`Available` / `Maintenance`).
- **`Reservations`** (`reservation_id` PK, `guest_id` FK, `room_id` FK) — Booking dates, guest count, total price, and status.
- **`Payments`** (`payment_id` PK, `reservation_id` FK) — Payment records linked to reservations.

See [er_diagram.md](docs/er_diagram.md) for the schema diagram and [flowchart.md](docs/flowchart.md) for the program flowchart.

## 4. Project Structure
```text
hotel sql/
├── database/
│   ├── init_db.py      # Database connection & automatic setup
│   ├── schema.sql      # Table creation script (DDL)
│   ├── seed.sql        # Sample data script (DML)
│   └── hotel.db        # SQLite database file (created automatically on first run)
├── docs/
│   ├── er_diagram.md   # Schema diagram (PK & FK relationships)
│   └── flowchart.md    # Application execution flowchart
├── main.py             # Console application entry point
└── README.md           # Project overview and instructions
```

## 5. How to Run
Requires **Python 3.9+** (uses Python's built-in `sqlite3` driver — no external package installation needed).

Run from the project folder:
```bash
python3 main.py
```
On the first run, `database/hotel.db` is automatically created from `schema.sql` and populated with sample records from `seed.sql`...
