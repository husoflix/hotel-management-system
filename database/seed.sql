-- ============================================================================
-- Hotel Reservation Management System
-- Seed Data (Realistic Fictional Sample Data)
-- ============================================================================

-- Ensure foreign keys are enabled
PRAGMA foreign_keys = ON;

-- ----------------------------------------------------------------------------
-- 1. Seed RoomTypes (4 types)
-- Base prices in cents:
-- Single:       $75.00/night  -> 7500 cents   (Max: 1)
-- Double:      $120.00/night  -> 12000 cents  (Max: 2)
-- Deluxe:      $180.00/night  -> 18000 cents  (Max: 3)
-- Family Suite: $250.00/night -> 25000 cents  (Max: 4)
-- ----------------------------------------------------------------------------
INSERT INTO RoomTypes (room_type_id, type_name, description, base_price_per_night_cents, max_occupancy) VALUES
(1, 'Single Room', 'Cozy single room with a queen bed and work desk', 7500, 1),
(2, 'Double Room', 'Spacious double room with king bed or twin beds', 12000, 2),
(3, 'Deluxe Suite', 'Luxury suite featuring city view, balcony, and mini-bar', 18000, 3),
(4, 'Family Suite', 'Two connected bedrooms with kitchenette and living lounge', 25000, 4);

-- ----------------------------------------------------------------------------
-- 2. Seed Rooms (16 rooms across 3 floors, with 1 Maintenance and 1 Inactive)
-- ----------------------------------------------------------------------------
INSERT INTO Rooms (room_id, room_number, room_type_id, floor, status) VALUES
(1,  '101', 1, 1, 'Available'),
(2,  '102', 1, 1, 'Available'),
(3,  '103', 1, 1, 'Available'),
(4,  '104', 2, 1, 'Available'),
(5,  '105', 2, 1, 'Maintenance'), -- Under plumbing maintenance
(6,  '201', 2, 2, 'Available'),
(7,  '202', 2, 2, 'Available'),
(8,  '203', 2, 2, 'Available'),
(9,  '204', 3, 2, 'Available'),
(10, '205', 3, 2, 'Available'),
(11, '301', 3, 3, 'Available'),
(12, '302', 3, 3, 'Available'),
(13, '303', 4, 3, 'Available'),
(14, '304', 4, 3, 'Available'),
(15, '305', 4, 3, 'Available'),
(16, '306', 4, 3, 'Inactive');    -- Out of service for renovation

-- ----------------------------------------------------------------------------
-- 3. Seed Guests (12 guests)
-- ----------------------------------------------------------------------------
INSERT INTO Guests (guest_id, first_name, last_name, email, phone, address) VALUES
(1,  'Alice',     'Johnson',  'alice.johnson@example.com',  '+1-555-0101', '124 Maple St, Boston, MA'),
(2,  'Bob',       'Smith',    'bob.smith@example.com',      '+1-555-0102', '456 Oak Ave, Seattle, WA'),
(3,  'Charlie',   'Brown',    'charlie.brown@example.com',  '+1-555-0103', '789 Pine Rd, Austin, TX'),
(4,  'Diana',     'Prince',   'diana.prince@example.com',   '+1-555-0104', '321 Elm Blvd, Chicago, IL'),
(5,  'Edward',    'Norton',   'edward.norton@example.com',  '+1-555-0105', '654 Birch Way, Denver, CO'),
(6,  'Fiona',     'Gallagher','fiona.g@example.com',        '+1-555-0106', '987 Cedar Ln, Miami, FL'),
(7,  'George',    'Miller',   'george.miller@example.com',  '+1-555-0107', '147 Walnut St, Atlanta, GA'),
(8,  'Hannah',    'Abbott',   'hannah.abbott@example.com',  '+1-555-0108', '258 Spruce Ct, Portland, OR'),
(9,  'Ian',       'Malcolm',  'ian.malcolm@example.com',    '+1-555-0109', '369 Ash Dr, San Diego, CA'),
(10, 'Julia',     'Roberts',  'julia.roberts@example.com',  '+1-555-0110', '741 Willow Pkwy, New York, NY'),
(11, 'Kevin',     'Bacon',    'kevin.bacon@example.com',    '+1-555-0111', '852 Chestnut St, Philadelphia, PA'),
(12, 'Laura',     'Palmer',   'laura.palmer@example.com',   '+1-555-0112', '963 Sycamore Ter, Twin Peaks, WA');

-- ----------------------------------------------------------------------------
-- 4. Seed Reservations (11 non-overlapping reservations)
-- All active reservations have strictly distinct dates per room.
-- ----------------------------------------------------------------------------
INSERT INTO Reservations (reservation_id, guest_id, room_id, check_in_date, check_out_date, num_guests, total_amount_cents, status, special_requests) VALUES
-- Past completed stays
(1,  1,  1,  '2026-10-01', '2026-10-04', 1, 22500,  'Completed', 'Quiet room requested'),               -- 3 nights @ 7500 = 22500
(2,  2,  4,  '2026-10-05', '2026-10-08', 2, 36000,  'Completed', 'Late check-in at 8 PM'),              -- 3 nights @ 12000 = 36000
(3,  3,  9,  '2026-10-10', '2026-10-12', 2, 36000,  'Completed', 'High floor requested'),               -- 2 nights @ 18000 = 36000
(4,  4,  13, '2026-10-15', '2026-10-20', 4, 125000, 'Completed', 'Extra towels and baby crib'),        -- 5 nights @ 25000 = 125000

-- Future confirmed stays
(5,  5,  1,  '2026-12-01', '2026-12-05', 1, 30000,  'Confirmed', 'Allergy-free bedding'),              -- 4 nights @ 7500 = 30000
(6,  6,  2,  '2026-12-03', '2026-12-06', 1, 22500,  'Confirmed', NULL),                                 -- 3 nights @ 7500 = 22500
(7,  7,  6,  '2026-12-10', '2026-12-15', 2, 60000,  'Confirmed', 'King bed preference'),                -- 5 nights @ 12000 = 60000
(8,  8,  9,  '2026-12-20', '2026-12-24', 3, 72000,  'Confirmed', 'Champagne welcome package'),         -- 4 nights @ 18000 = 72000
(9,  9,  10, '2026-12-24', '2026-12-28', 2, 72000,  'Confirmed', 'Airport shuttle required'),           -- 4 nights @ 18000 = 72000
(10, 10, 14, '2026-12-28', '2027-01-02', 4, 125000, 'Confirmed', 'New Year package'),                  -- 5 nights @ 25000 = 125000

-- A cancelled reservation (dates intentionally overlap reservation 5 to demonstrate cancelled bookings do not block)
(11, 11, 1,  '2026-12-02', '2026-12-04', 1, 15000,  'Cancelled', 'Cancelled due to flight change');

-- ----------------------------------------------------------------------------
-- 5. Seed Payments (9 transactions)
-- ----------------------------------------------------------------------------
INSERT INTO Payments (payment_id, reservation_id, amount_cents, payment_date, payment_method, status, transaction_reference) VALUES
(1, 1,  22500,  '2026-10-01 14:10:00', 'Credit Card',   'Paid',     'TXN-20261001-0001'),
(2, 2,  36000,  '2026-10-05 15:30:00', 'Debit Card',    'Paid',     'TXN-20261005-0002'),
(3, 3,  36000,  '2026-10-10 12:45:00', 'Cash',          'Paid',     'TXN-20261010-0003'),
(4, 4,  125000, '2026-10-15 16:00:00', 'Credit Card',   'Paid',     'TXN-20261015-0004'),
(5, 5,  30000,  '2026-11-20 09:15:00', 'Online',        'Paid',     'TXN-20261120-0005'),
(6, 7,  60000,  '2026-11-22 11:20:00', 'Bank Transfer', 'Paid',     'TXN-20261122-0006'),
(7, 8,  72000,  '2026-11-25 18:05:00', 'Credit Card',   'Paid',     'TXN-20261125-0007'),
(8, 10, 50000,  '2026-11-26 10:00:00', 'Credit Card',   'Pending',  'TXN-20261126-0008'), -- Deposit paid
(9, 11, 15000,  '2026-11-15 13:00:00', 'Credit Card',   'Refunded', 'TXN-20261115-0009'); -- Full refund for cancelled stay
