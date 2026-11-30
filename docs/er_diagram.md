# Database Schema Diagram (ER Diagram)

```mermaid
erDiagram
    Guests ||--o{ Reservations : "makes"
    RoomTypes ||--o{ Rooms : "categorizes"
    Rooms ||--o{ Reservations : "booked in"
    Reservations ||--o{ Payments : "paid via"

    Guests {
        INTEGER guest_id PK
        TEXT first_name
        TEXT last_name
        TEXT email "UNIQUE"
        TEXT phone
    }

    RoomTypes {
        INTEGER room_type_id PK
        TEXT type_name "UNIQUE"
        TEXT description
        REAL price_per_night
        INTEGER max_occupancy
    }

    Rooms {
        INTEGER room_id PK
        TEXT room_number "UNIQUE"
        INTEGER room_type_id FK
        INTEGER floor
        TEXT status
    }

    Reservations {
        INTEGER reservation_id PK
        INTEGER guest_id FK
        INTEGER room_id FK
        TEXT check_in_date
        TEXT check_out_date
        INTEGER num_guests
        REAL total_amount
        TEXT status
    }

    Payments {
        INTEGER payment_id PK
        INTEGER reservation_id FK
        REAL amount
        TEXT payment_date
        TEXT payment_method
    }
```

## Primary & Foreign Keys Summary

| Table | Primary Key (PK) | Foreign Keys (FK) |
| :--- | :--- | :--- |
| **Guests** | `guest_id` | — |
| **RoomTypes** | `room_type_id` | — |
| **Rooms** | `room_id` | `room_type_id` &rarr; `RoomTypes(room_type_id)` |
| **Reservations** | `reservation_id` | `guest_id` &rarr; `Guests(guest_id)`<br>`room_id` &rarr; `Rooms(room_id)` |
| **Payments** | `payment_id` | `reservation_id` &rarr; `Reservations(reservation_id)` |
