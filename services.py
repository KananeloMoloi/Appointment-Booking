from http.server import SimpleHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
from datetime import date, datetime
import Classes as cls
from urllib.parse import urlparse, parse_qs
import sqlite3

Frontend = Path(__file__).parent 
Database = Frontend /'appoitnments.db'

# Temporary service data.

services = [
    {
        "id": 1,
        "name": "Haircut",
        "description": "A stylish haircut for men and women.",
        "price": 25.00,
    },
   {
        "id": 2,
        "name": "Beard Trim",
        "description": "Precision beard trimming and shaping",
        "price": 15.00,
    },
    {
        "id": 3,
        "name": "Shave",
        "description": "Complete shave with hot towel treatment",
        "price": 20.00,
    },
    
]
#Temporary in-memory booking storage
#bookings= []
def get_connection():
    connection = sqlite3.connect(Database)
    connection.row_factory = sqlite3.Row
    return connection

def initialize_database():
    with get_connection() as connection:
        connection.execute("""CREATE TABLE IF NOT EXISTS appointments(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            service TEXT NOT NULL,
            price REAL NOT NULL,
            customer_name TEXT NOT NULL,
            customer_lastname TEXT NOT NULL,
            cellNo TEXT NOT NULL,
            appointment_date TEXT NOT NULL,
            appointment_time TEXT NOT NULL,
            received_at TEXT,
            status TEXT NOT NULL DEFAULT 'pending'
        )""")
        connection.execute("""CREATE TABLE IF NOT EXISTS notifications(
            id INTEGER PRIMARY KEY AUTOINCREMENT, 
            appointment_id INTERGER NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL,
                is_read INTERGER NOT NULL DEFAULT 0,
                FOREIGN KEY (appointment_id) REFERENCES appointments(id)
        )""")
        columns = [
            column['name']
            for column in connection.execute('PRAGMA table_info(appointments)').fetchall()
        ]
        if 'received_at' not in columns:
            connection.execute("""ALTER  TABLE appointments
            ADD COLUMN  received_at TEXT""")
def row_to_dict(row):
    return dict(row) if row else None

class myHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(Frontend), **kwargs)

    def send_json(self, status_code, payload):
        response = json.dumps(payload).encode('utf-8')
        self.send_response(status_code)
        self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin','*')
        self.send_header('Access-Control-Allow-Methods','GET, POST,PATCH,PUT, OPTIONS')
        self.send_header('Access-Control-Allow-Headers','Content-Type')
        self.send_header('Content-Length',str(len(response)))
        self.end_headers()
        self.wfile.write(response)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin','*')
        self.send_header('Access-Control-Allow-Methods','GET, POST,PUT,PATCH,OPTIONS')
        self.send_header('Access-Control-Allow-Headers','Content-Type')
        self.end_headers()

   
    def do_GET(self):
        print(f"Received GET request for {self.path}")

        parsed = urlparse(self.path)
        path = parsed.path

        # Get available services
        if path == "/services":
            return self.send_json(200, services)

        # Get appointments
        elif path == "/appointments":
            params = parse_qs(parsed.query)

            search = params.get('search', [''])[0].strip()
            status = params.get('status', [''])[0].strip()
            date_filter = params.get('date', [''])[0].strip()
            sort = params.get('sort', ['date_asc'])[0]

            sort_columns = {
                'date_asc': 'appointment_date ASC, appointment_time ASC',
                'date_desc': 'appointment_date DESC, appointment_time DESC',
                'time_asc': 'appointment_date ASC, appointment_time ASC',
                'time_desc': 'appointment_date DESC, appointment_time DESC',
                'name_asc': 'customer_name COLLATE NOCASE ASC, customer_lastname COLLATE NOCASE ASC',
                'received_desc': 'received_at DESC',
            }

            order_by = sort_columns.get(sort, sort_columns['date_asc'])

            sql = 'SELECT * FROM appointments WHERE 1=1'
            values = []

            if search:
                sql += ' AND (customer_name LIKE ? OR customer_lastname LIKE ? OR cellNo LIKE ? OR service LIKE ?)'
                term = f'%{search}%'
                values.extend([term, term, term, term])

            if status:
                sql += ' AND status = ?'
                values.append(status)

            if date_filter:
                sql += ' AND appointment_date = ?'
                values.append(date_filter)

            sql += f' ORDER BY {order_by}'

            with get_connection() as connection:
                rows = connection.execute(sql, values).fetchall()

            return self.send_json(
                200,
                [row_to_dict(row) for row in rows]
            )

        # Dashboard statistics
        elif path == '/dashboard-stats':
            today = date.today().isoformat()

            with get_connection() as connection:
                total = connection.execute(
                    'SELECT COUNT(*) FROM appointments'
                ).fetchone()[0]

                pending = connection.execute(
                    "SELECT COUNT(*) FROM appointments WHERE status = 'Pending'"
                ).fetchone()[0]

                upcoming = connection.execute(
                    """
                    SELECT COUNT(*) FROM appointments
                    WHERE appointment_date >= ?
                    AND status NOT IN ('Cancelled', 'Completed')
                    """,
                    (today,)
                ).fetchone()[0]

                today_count = connection.execute(
                    'SELECT COUNT(*) FROM appointments WHERE appointment_date = ?',
                    (today,)
                ).fetchone()[0]

            return self.send_json(200, {
                'total': total,
                'pending': pending,
                'upcoming': upcoming,
                'today': today_count
            })

        # Notifications
        elif path == '/notifications':
            with get_connection() as connection:
                rows = connection.execute("""
                    SELECT
                        n.id,
                        n.appointment_id,
                        n.message,
                        n.created_at,
                        n.is_read,
                        a.customer_name,
                        a.customer_lastname,
                        a.service,
                        a.appointment_date,
                        a.appointment_time
                    FROM notifications n
                    JOIN appointments a ON a.id = n.appointment_id
                    ORDER BY n.created_at DESC
                    LIMIT 30
                """).fetchall()

                unread = connection.execute(
                    'SELECT COUNT(*) FROM notifications WHERE is_read = 0'
                ).fetchone()[0]

            return self.send_json(200, {
                'items': [row_to_dict(row) for row in rows],
                'unread': unread
            })

        # Booking page
        elif path == '/':
            self.path = '/bookings.html'

        # Serve HTML, CSS, JavaScript and other static files
        return super().do_GET()


    def do_POST(self):
        path = urlparse(self.path).path
        if path != '/bookings':
            self.send_json(404,{'error':'Endpoint not found.'})
            return

        try:
            conent_length = int(self.headers.get('Content-Length',0))
            body = self.rfile.read(conent_length)
            booking_data = json.loads(body.decode('utf-8'))

            required_fields = [
                'service',
                'price',
                'customer_name',
                'customer_lastname',
                'cellNo',
                'appointment_date',
                'appointment_time',
            ]
            for field in required_fields:
                if not str(booking_data.get(field,'')).strip():
                    raise ValueError(f'Missing required field: {field}')

            #Validate the date format
            appointment_date = date.fromisoformat(booking_data['appointment_date'])
            datetime.strptime(booking_data['appointment_time'],'%H:%M')
            if appointment_date< date.today():
                raise ValueError('Please choose today or a future appointmnet date')

            # Confirm that the selected service exeists and use its actual price

            selected_service = next(
                (item for item in services if item['name']== booking_data['service']),None,
            )
            if selected_service is None:
                raise ValueError('The selected service is not available.')

            received_at = datetime.now().astimezone().isoformat(timespec='seconds')
            with get_connection() as connection:
                cursor = connection.execute("""
                INSERT INTO appointments
                (service, price, customer_name, customer_lastname,cellNo,appointment_date, appointment_time, received_at, status)VALUES (?,?,?,?,?,?,?,?, 'Pending')""",(
                    selected_service['name'],selected_service['price'],booking_data['customer_name'].strip(), booking_data['customer_lastname'].strip(), booking_data['cellNo'].strip(),appointment_date.isoformat(),booking_data['appointment_time'],received_at
                ))
                appointment_id= cursor.lastrowid
                connection.execute("""
                INSERT INTO notifications (appointment_id, message, created_at)
                VALUES (?,?,?)""",(
                    appointment_id,f'New appointment request from {booking_data['customer_name'].strip()} {booking_data['customer_lastname'].strip()}', received_at
                ))
            booking = {
                'id': appointment_id,
                'service': selected_service['name'],
                'price': selected_service['price'],
                'customer_name': booking_data['customer_name'].strip(),
                'customer_lastname': booking_data['customer_lastname'].strip(),
                'cellNo': booking_data['cellNo'].strip(),
                'appointment_date':appointment_date.isoformat(),
                'appointment_time': booking_data['appointment_time'],
                'received_at': received_at,
                'status': 'Pending'
            }

            print('\nNEW APPOINTMENT RECEIVED')
            print(json.dumps(booking, indent=2))

            self.send_json(201, {
                'message':'Your appoitnment has been submitted successfully',
                'booking':booking
            })
        except(ValueError, json.JSONDecodeError)as error:
            self.send_json(400,{'error': str(error)})
        except Exception as error:
            import traceback
            print('\n--------Booking Database--------')
            traceback.print_exc()
            #print('Booking error: ', error)
            #return self.send_json(500,{'error': 'The appointment could not be saved please try again'})
            return self.send_json(500, {'error': str(error)})

    def do_PATCH(self):
        path = urlparse(self.path).path
        if not path.startswith('/appointments/'):
            return self.send_json(404, {'error':'Endpoint not found.'})

        try:
            appointment_id = int(path.rsplit('/',1)[-1])
            content_length = int(self.headers.get('Content-Length',0))
            data = json.loads(self.rfile.read(content_length).decode('utf-8'))
            new_status= data.get('status')
            allowed = {'Pending','Confirmed','Completed','Cancelled'}
            if new_status not in allowed:
                raise ValueError('Invlid appointment status.')

            with get_connection() as connection:
                cursor = connection.execute(
                    'UPDATE appointments SET status = ? WHERE if =?',(
                        new_status, appointment_id
                    )
                )
            if cursor.rowcount == 0:
                return self.send_json(404, {'error': 'Appointment not found'})
            return self.send_json(200, {'message': 'Appointment status updated.', 'status':new_status})
        
        except (ValueError, json.JSONDecodeError) as error:
            return self.send_json(400, {'error': str(error)})

        except Exception as error:
            print('Update error: ', error)
            return self.send_json(500, {'error': 'Could not update appointment'})
    def do_PUT(self):
        path = urlparse(self.path).path
        if path == '/notifications/read-all':
            with get_connection() as connection:
                connection.excecute('UPDATE notifications SET is_read=1')
            return self.send_json(200, {'message':'Notification marked as read'})
        return self.send_json(404,{'error':'Endpoint not found'})


if __name__ == '__main__':
    initialize_database()
    server = HTTPServer(("127.0.0.1", 8000), myHandler)
    print(f'Databas: {Database}')
    print("Server started at http://127.0.0.1:8000")
    print('Booking page: http://127.0.0.1:8000/bookings.html')
    print('Dashboard: http://127.0.0.1:8000/dashboard.html')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nServer stopped.')
        server.server_close()