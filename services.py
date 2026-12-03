from http.server import SimpleHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
from datetime import date
import Classes as cls

Frontend = Path(__file__).parent 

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
bookings= []

class myHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(Frontend), **kwargs)

    def send_json(self, status_code, payload):
        response = json.dumps(payload).encode('utf-8')
        self.send_response(status_code)
        self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin','*')
        self.send_header('Access-Control-Allow-Methods','GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers','Content-Type')
        self.send_header('Content-Length',str(len(response)))
        self.end_headers()
        self.wfile.write(response)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin','*')
        self.send_header('Access-Control-Allow-Methods','GET, POST,OPTIONS')
        self.send_header('Access-Control-Allow-Headers','Content-Type')

    def do_GET(self):
        print(f"Received GET request for {self.path}")
        if self.path == "/services":
            self.send_json(200, services)

        elif self.path == "/":
            self.path = "/bookings.html"
            super().do_GET()
        else:
            super().do_GET()

    def do_POST(self):
        if self.path != '/bookings':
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
                if not booking_data.get(field):
                    raise ValueError(f'Missing required field: {field}')

            #Validate the date format
            appointment_date = date.fromisoformat(booking_data['appointment_date'])

            # Confirm that the selected service exeists and use its actual price

            selected_service = next(
                (item for item in services if item['name']== booking_data['service']),None,
            )
            if selected_service is None:
                raise ValueError('The selected service is not available.')

            booking_data['price']= selected_service['price']
            booking_data['id'] = len(bookings)+1
            bookings.append(booking_data)

            print('\nNEW APPOINTMENT RECEIVED')
            print(json.dumps(booking_data, indent=2))

            self.send_json(201, {
                'message':'Your appoitnment has been submitted successfully',
                'booking':booking_data
            })
        except(ValueError, json.JSONDecodeError)as error:
            self.send_json(400,{'error': str(error)})


if __name__ == '__main__':
    server = HTTPServer(("127.0.0.1", 8000), myHandler)
    print("Server started at http://127.0.0.1:8000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nServer stopped.')
        server.server_close()