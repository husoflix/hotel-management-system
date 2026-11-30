# Hotel Reservation Management System

This application, developed using Python and SQLite, you can view guest information, check room statuses, create reservations and keep track of payment records.

The application runs through the terminal, and operations are performed using a menu.

## What Can You Do With This Project?

The main operations available in the application are:

- **View Rooms:** You can view the rooms in the hotel, room types, prices and their current statuses.
- **View Guests:** You can access the information of guests registered in the system.
- **View Reservations:** You can review existing reservations and their details.
- **Search Reservations:** You can search for reservations by guest name.
- **Check Room Availability:** You can check available rooms based on check-in and check-out dates, as well as the number of guests.
- **Add Guests:** You can register new guests in the system.
- **Create Reservations:** You can create new reservations using guest and room information.
- **Update Reservations:** You can change the status of existing reservations.
- **Delete Guests:** You can delete guest records when the required conditions are met.

## Database Structure

We used SQLite to store the data. The reason we chose SQLite is that it can work together with the application without requiring a separate database server installation.

Our database consists of five main tables:

| Table | Description |
|---|---|
| `Guests` | Stores guests' names, surnames and contact information. |
| `RoomTypes` | Stores room types, prices and capacity information. |
| `Rooms` | Stores room numbers, floor information and room statuses. |
| `Reservations` | Stores reservation dates and guest information. |
| `Payments` | Stores payment information related to reservations. |

Primary Key and Foreign Key relationships are used between these tables.

Those who want to examine the database structure in more detail can take a look at the ER diagram in the `docs` folder.

## Project Structure

```text
hotel-management-system/
│
├── database/
│   ├── init_db.py
│   ├── schema.sql
│   ├── seed.sql
│   └── hotel.db
│
├── docs/
│   ├── er_diagram.md
│   └── flowchart.md
│
├── main.py
├── ER Diagram.png
└── README.md
```

## How to Run

To run the project, having Python installed on your computer is sufficient.

You can start the application by running the following command in the terminal:

```bash
python main.py
```

When the application is run for the first time, the required database and tables are created. Sample records are also added to the database.

After the setup is complete, you can perform operations through the menu displayed in the terminal.

## Technologies Used

- Python
- SQL

## Project Team

This project was developed by:

- 23121148 – Ramazan Efe TÜRKMEN
- 23121123 – Hüseyin Yiğit YEŞİL
