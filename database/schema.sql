-- ============================================================================
-- Hotel Reservation Management System
-- Database Schema (SQLite 3)
-- ============================================================================

-- Enable Foreign Key enforcement
PRAGMA foreign_keys = ON;

-- ----------------------------------------------------------------------------
-- 1. Guests Table
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS Guests (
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

-- ----------------------------------------------------------------------------
-- 2. RoomTypes Table
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS RoomTypes (
    room_type_id INTEGER PRIMARY KEY AUTOINCREMENT,
    type_name TEXT NOT NULL UNIQUE,
    description TEXT,
    base_price_per_night_cents INTEGER NOT NULL,
    max_occupancy INTEGER NOT NULL DEFAULT 1,
    CONSTRAINT chk_room_type_name CHECK (LENGTH(TRIM(type_name)) > 0),
    CONSTRAINT chk_base_price_cents CHECK (base_price_per_night_cents > 0),
    CONSTRAINT chk_max_occupancy CHECK (max_occupancy >= 1)
);

-- ----------------------------------------------------------------------------
-- 3. Rooms Table
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS Rooms (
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

-- ----------------------------------------------------------------------------
-- 4. Reservations Table
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS Reservations (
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
    CONSTRAINT chk_res_date_order CHECK (check_out_date > check_in_date),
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

-- ----------------------------------------------------------------------------
-- 5. Payments Table
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS Payments (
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

-- ----------------------------------------------------------------------------
-- Indexes for Query Performance
-- ----------------------------------------------------------------------------
CREATE INDEX IF NOT EXISTS idx_guests_email ON Guests(email);
CREATE INDEX IF NOT EXISTS idx_rooms_operational ON Rooms(status, room_type_id);
CREATE INDEX IF NOT EXISTS idx_reservations_room_active ON Reservations(room_id, status, check_in_date, check_out_date);
CREATE INDEX IF NOT EXISTS idx_reservations_guest ON Reservations(guest_id);
CREATE INDEX IF NOT EXISTS idx_payments_reservation ON Payments(reservation_id);

-- ----------------------------------------------------------------------------
-- Triggers for Business Integrity and Concurrency Control
-- ----------------------------------------------------------------------------

-- Trigger: Enforce rules BEFORE INSERT on Reservations
CREATE TRIGGER IF NOT EXISTS trg_reservations_before_insert
BEFORE INSERT ON Reservations
FOR EACH ROW
BEGIN
    -- 1. Prevent reservation if room is in Maintenance or Inactive status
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

-- Trigger: Enforce rules BEFORE UPDATE on Reservations
CREATE TRIGGER IF NOT EXISTS trg_reservations_before_update
BEFORE UPDATE OF room_id, check_in_date, check_out_date, num_guests, status ON Reservations
FOR EACH ROW
BEGIN
    -- 1. Prevent reservation if room is in Maintenance or Inactive status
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

    -- 3. Prevent overlapping active reservations (excluding the current row being updated)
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
