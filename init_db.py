import sqlite3
import os

DB_PATH = 'bookings.db'

def init_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create Users Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'user'
    )
    ''')

    # Create Routes Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS routes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source TEXT NOT NULL,
        destination TEXT NOT NULL,
        distance TEXT NOT NULL,
        estimated_time TEXT NOT NULL,
        fare REAL NOT NULL
    )
    ''')

    # Create Buses Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS buses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        route_id INTEGER,
        bus_number TEXT NOT NULL,
        departure_time TEXT NOT NULL,
        arrival_time TEXT NOT NULL,
        total_seats INTEGER NOT NULL,
        available_seats INTEGER NOT NULL,
        status TEXT NOT NULL DEFAULT 'On Time',
        FOREIGN KEY(route_id) REFERENCES routes(id)
    )
    ''')

    # Create Bookings Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        bus_id INTEGER,
        passenger_name TEXT NOT NULL,
        seats INTEGER NOT NULL,
        total_fare REAL NOT NULL,
        booking_date TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Confirmed',
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(bus_id) REFERENCES buses(id)
    )
    ''')

    # Insert Dummy Users
    cursor.execute("INSERT INTO users (username, password, role) VALUES ('admin', 'admin123', 'admin')")
    cursor.execute("INSERT INTO users (username, password, role) VALUES ('john', 'john123', 'user')")
    
    # Insert Dummy Routes
    routes = [
        ('Downtown', 'Airport', '25 km', '45 mins', 15.0),
        ('City Center', 'North Park', '12 km', '25 mins', 5.0),
        ('West Station', 'East Tech Hub', '30 km', '60 mins', 8.5),
        ('South Mall', 'North Park', '18 km', '40 mins', 6.0)
    ]
    cursor.executemany("INSERT INTO routes (source, destination, distance, estimated_time, fare) VALUES (?, ?, ?, ?, ?)", routes)

    # Insert Dummy Buses
    buses = [
        (1, 'BUS-101', '08:00', '08:45', 40, 40, 'On Time'),
        (1, 'BUS-102', '12:00', '12:45', 40, 38, 'Delayed'),
        (2, 'BUS-201', '09:00', '09:25', 30, 15, 'On Time'),
        (3, 'BUS-301', '07:30', '08:30', 50, 50, 'On Time'),
        (4, 'BUS-401', '10:15', '10:55', 40, 40, 'On Time')
    ]
    cursor.executemany("INSERT INTO buses (route_id, bus_number, departure_time, arrival_time, total_seats, available_seats, status) VALUES (?, ?, ?, ?, ?, ?, ?)", buses)

    # Calculate actual id of john
    john_id = 2
    bus_201_id = 3
    
    # Insert Dummy Booking
    cursor.execute(
        "INSERT INTO bookings (user_id, bus_id, passenger_name, seats, total_fare, booking_date) VALUES (?, ?, ?, ?, ?, datetime('now'))",
        (john_id, bus_201_id, 'John Doe', 2, 10.0)
    )

    conn.commit()
    conn.close()
    print("Database initialized successfully with schema and dummy data.")

if __name__ == '__main__':
    init_db()
