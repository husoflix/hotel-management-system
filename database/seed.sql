-- ============================================================================
-- Hotel Reservation Management System - Sample Data
-- Term Project - Part 1
-- ============================================================================

PRAGMA foreign_keys = ON;

-- 1. RoomTypes
INSERT INTO RoomTypes (room_type_id, type_name, description, price_per_night, max_occupancy) VALUES
(1, 'Single Room',  'Standard single room with queen bed',          75.00,  1),
(2, 'Double Room',  'Spacious double room with king or twin beds', 120.00,  2),
(3, 'Deluxe Suite', 'Suite with city view and balcony',            180.00,  3),
(4, 'Family Suite', 'Two bedrooms with living area',               250.00,  4);

-- 2. Rooms
INSERT INTO Rooms (room_id, room_number, room_type_id, floor, status) VALUES
(1, '101', 1, 1, 'Available'),
(2, '102', 1, 1, 'Available'),
(3, '103', 2, 1, 'Available'),
(4, '104', 2, 1, 'Maintenance'),
(5, '201', 2, 2, 'Available'),
(6, '202', 3, 2, 'Available'),
(7, '301', 3, 3, 'Available'),
(8, '302', 4, 3, 'Available');

-- 3. Guests (Guest #7 has no reservations yet, useful for testing DELETE)
INSERT INTO Guests (guest_id, first_name, last_name, email, phone) VALUES
(1, 'Alice',   'Johnson', 'alice.johnson@example.com', '+1-555-0101'),
(2, 'Bob',     'Smith',   'bob.smith@example.com',     '+1-555-0102'),
(3, 'Charlie', 'Brown',   'charlie.brown@example.com', '+1-555-0103'),
(4, 'Diana',   'Prince',  'diana.prince@example.com',  '+1-555-0104'),
(5, 'Edward',  'Norton',  'edward.norton@example.com', '+1-555-0105'),
(6, 'Fiona',   'Miller',  'fiona.miller@example.com',  '+1-555-0106'),
(7, 'George',  'Clark',   'george.clark@example.com',  '+1-555-0107');

-- 4. Reservations
INSERT INTO Reservations (reservation_id, guest_id, room_id, check_in_date, check_out_date, num_guests, total_amount, status) VALUES
(1, 1, 1, '2026-10-01', '2026-10-04', 1, 225.00, 'Completed'),
(2, 2, 3, '2026-10-10', '2026-10-13', 2, 360.00, 'Completed'),
(3, 3, 6, '2026-12-05', '2026-12-08', 2, 540.00, 'Confirmed'),
(4, 4, 8, '2026-12-10', '2026-12-14', 4, 1000.00, 'Confirmed'),
(5, 5, 5, '2026-12-15', '2026-12-17', 2, 240.00, 'Confirmed'),
(6, 6, 2, '2026-12-01', '2026-12-03', 1, 150.00, 'Cancelled');

-- 5. Payments
INSERT INTO Payments (payment_id, reservation_id, amount, payment_date, payment_method) VALUES
(1, 1, 225.00, '2026-10-01', 'Credit Card'),
(2, 2, 360.00, '2026-10-10', 'Debit Card'),
(3, 3, 540.00, '2026-11-20', 'Credit Card'),
(4, 4, 500.00, '2026-11-25', 'Bank Transfer'),
(5, 5, 240.00, '2026-11-28', 'Cash');
