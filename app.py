from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3

app = Flask(__name__)
CORS(app)
DB_PATH = 'bookings.db'

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')

    conn = get_db_connection()
    user = conn.execute("SELECT id, username, role FROM users WHERE username = ? AND password = ?", (username, password)).fetchone()
    conn.close()

    if user:
        return jsonify({'success': True, 'id': user['id'], 'username': user['username'], 'role': user['role']})
    return jsonify({'success': False, 'message': 'Invalid credentials'}), 401

@app.route('/api/locations', methods=['GET'])
def get_locations():
    conn = get_db_connection()
    sources = conn.execute("SELECT DISTINCT source FROM routes").fetchall()
    destinations = conn.execute("SELECT DISTINCT destination FROM routes").fetchall()
    conn.close()

    return jsonify({
        'sources': [s['source'] for s in sources],
        'destinations': [d['destination'] for d in destinations]
    })

@app.route('/api/search', methods=['GET'])
def search_buses():
    source = request.args.get('source')
    destination = request.args.get('destination')

    conn = get_db_connection()
    query = """
        SELECT b.id, b.bus_number, b.departure_time, b.arrival_time, b.available_seats, b.status, 
               r.source, r.destination, r.distance, r.estimated_time, r.fare
        FROM buses b
        JOIN routes r ON b.route_id = r.id
        WHERE r.source = ? AND r.destination = ?
    """
    buses = conn.execute(query, (source, destination)).fetchall()
    conn.close()

    return jsonify([dict(b) for b in buses])

@app.route('/api/book', methods=['POST'])
def book_ticket():
    data = request.json
    user_id = data.get('user_id')
    bus_id = data.get('bus_id')
    passenger_name = data.get('passenger_name')
    seats = data.get('seats')

    conn = get_db_connection()
    try:
        # Check seats
        bus = conn.execute("SELECT available_seats, id FROM buses WHERE id = ?", (bus_id,)).fetchone()
        if not bus or bus['available_seats'] < seats:
            return jsonify({'success': False, 'message': 'Not enough seats available'}), 400

        # Sub query fare
        bus_info = conn.execute("SELECT r.fare FROM buses b JOIN routes r ON b.route_id = r.id WHERE b.id = ?", (bus_id,)).fetchone()
        total_fare = bus_info['fare'] * seats

        # Update seats
        conn.execute("UPDATE buses SET available_seats = available_seats - ? WHERE id = ?", (seats, bus_id))

        # Insert booking
        conn.execute("""
            INSERT INTO bookings (user_id, bus_id, passenger_name, seats, total_fare, booking_date)
            VALUES (?, ?, ?, ?, ?, datetime('now'))
        """, (user_id, bus_id, passenger_name, seats, total_fare))

        conn.commit()
        return jsonify({'success': True, 'message': 'Booking successful!'})
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500
    finally:
        conn.close()

@app.route('/api/bookings/<int:user_id>', methods=['GET'])
def get_user_bookings(user_id):
    conn = get_db_connection()
    query = """
        SELECT bk.id, bk.passenger_name, bk.seats, bk.total_fare, bk.booking_date, bk.status as booking_status,
               b.bus_number, b.departure_time, b.arrival_time,
               r.source, r.destination
        FROM bookings bk
        JOIN buses b ON bk.bus_id = b.id
        JOIN routes r ON b.route_id = r.id
        WHERE bk.user_id = ?
        ORDER BY bk.booking_date DESC
    """
    bookings = conn.execute(query, (user_id,)).fetchall()
    conn.close()
    return jsonify([dict(b) for b in bookings])

@app.route('/api/admin/bookings', methods=['GET'])
def get_all_bookings():
    conn = get_db_connection()
    query = """
        SELECT bk.id, bk.passenger_name, bk.seats, bk.total_fare, bk.booking_date, bk.status as booking_status,
               u.username, b.bus_number, r.source, r.destination
        FROM bookings bk
        JOIN users u ON bk.user_id = u.id
        JOIN buses b ON bk.bus_id = b.id
        JOIN routes r ON b.route_id = r.id
        ORDER BY bk.booking_date DESC
    """
    bookings = conn.execute(query).fetchall()
    conn.close()
    return jsonify([dict(b) for b in bookings])

@app.route('/api/admin/routes_buses', methods=['GET'])
def get_routes_and_buses():
    conn = get_db_connection()
    routes = conn.execute("SELECT * FROM routes").fetchall()
    buses = conn.execute("SELECT b.*, r.source, r.destination FROM buses b JOIN routes r ON b.route_id = r.id").fetchall()
    conn.close()
    return jsonify({
        'routes': [dict(r) for r in routes],
        'buses': [dict(b) for b in buses]
    })

@app.route('/api/admin/bus/<int:bus_id>/status', methods=['PUT'])
def update_bus_status(bus_id):
    data = request.json
    status = data.get('status')
    conn = get_db_connection()
    conn.execute("UPDATE buses SET status = ? WHERE id = ?", (status, bus_id))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
