from http.server import SimpleHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import Classes as cls

Frontend = Path(__file__).parent 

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
class myHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(Frontend), **kwargs)

    def do_GET(self):
        print(f"Received GET request for {self.path}")
        if self.path == "/services":
            self.send_response(200)

            data = json.dumps(services).encode('utf-8')
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "http://127.0.0.1:5500")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        elif self.path == "/":
            self.path = "/bookings.html"
            return super().do_GET()
        else:
            super().do_GET()

server = HTTPServer(("127.0.0.1", 8000), myHandler)
print("Server started at http://127.0.0.1:8000")

server.serve_forever()