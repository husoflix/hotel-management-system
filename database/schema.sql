-- ============================================================================
-- Hotel Reservation Management System - Database Schema (SQLite)
-- Term Project - Part 1
-- ============================================================================

PRAGMA foreign_keys = ON;

-- 1. Guests Table
CREATE TABLE IF NOT EXISTS Guests (
    guest_id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    phone TEXT NOT NULL
);

-- 2. RoomTypes Table
CREATE TABLE IF NOT EXISTS RoomTypes (
    room_type_id INTEGER PRIMARY KEY AUTOINCREMENT,
    type_name TEXT NOT NULL UNIQUE,
    description TEXT,
    price_per_night REAL NOT NULL CHECK (price_per_night > 0),
    max_occupancy INTEGER NOT NULL CHECK (max_occupancy >= 1)
);

-- 3. Rooms Table
CREATE TABLE IF NOT EXISTS Rooms (
    room_id INTEGER PRIMARY KEY AUTOINCREMENT,
    room_number TEXT NOT NULL UNIQUE,
    room_type_id INTEGER NOT NULL,
    floor INTEGER NOT NULL CHECK (floor >= 0),
    status TEXT NOT NULL DEFAULT 'Available' CHECK (status IN ('Available', 'Maintenance')),
    FOREIGN KEY (room_type_id) REFERENCES RoomTypes(room_type_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- 4. Reservations Table
CREATE TABLE IF NOT EXISTS Reservations (
    reservation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    guest_id INTEGER NOT NULL,
    room_id INTEGER NOT NULL,
    check_in_date TEXT NOT NULL,
    check_out_date TEXT NOT NULL,
    num_guests INTEGER NOT NULL DEFAULT 1 CHECK (num_guests >= 1),
    total_amount REAL NOT NULL CHECK (total_amount >= 0),
    status TEXT NOT NULL DEFAULT 'Confirmed' CHECK (status IN ('Confirmed', 'Completed', 'Cancelled')),
    FOREIGN KEY (guest_id) REFERENCES Guests(guest_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    FOREIGN KEY (room_id) REFERENCES Rooms(room_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CHECK (check_out_date > check_in_date)
);

-- 5. Payments Table
CREATE TABLE IF NOT EXISTS Payments (
    payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    reservation_id INTEGER NOT NULL,
    amount REAL NOT NULL CHECK (amount > 0),
    payment_date TEXT NOT NULL DEFAULT (DATE('now')),
    payment_method TEXT NOT NULL CHECK (payment_method IN ('Cash', 'Credit Card', 'Debit Card', 'Bank Transfer')),
    FOREIGN KEY (reservation_id) REFERENCES Reservations(reservation_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);
