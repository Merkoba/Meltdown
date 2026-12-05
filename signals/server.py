import http.server
import socketserver
import json
from urllib.parse import urlparse

PORT = 9476


class SimpleHTTPRequestHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        parsed_path = urlparse(self.path)

        # We handle /submit as specified in your configuration
        if parsed_path.path == "/submit":
            content_length = int(self.headers.get("Content-Length", 0))
            post_data = self.rfile.read(content_length)

            print("\n--- Received POST request on /submit ---")
            print(f"Headers:\n{self.headers}")

            body = post_data.decode("utf-8")
            print(f"Raw Body:\n{body}")

            # Try to parse and display as JSON if it's sent that way
            try:
                data = json.loads(body)
                print(f"Parsed JSON Data:\n{json.dumps(data, indent=4)}")
            except json.JSONDecodeError:
                # Might be URL-encoded or plain text
                pass

            print("----------------------------------------\n")

            # Send response status code 200 (OK)
            self.send_response(200)

            # Send headers
            self.send_header("Content-type", "text/plain")
            self.end_headers()

            # Send response body
            self.wfile.write(b"Data received successfully")
        else:
            self.send_response(404)
            self.send_header("Content-type", "text/plain")
            self.end_headers()
            self.wfile.write(b"Endpoint not found")

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/plain")
        self.end_headers()
        self.wfile.write(b"Server is running. Send POST requests to /submit.")


if __name__ == "__main__":
    # Use socketserver to run the server on the specified port
    with socketserver.TCPServer(("127.0.0.1", PORT), SimpleHTTPRequestHandler) as httpd:
        print(f"Starting test server on port {PORT}...")
        print(f"Listening for POST requests at http://localhost:{PORT}/submit")
        print("Press Ctrl+C to stop.")

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server...")

        httpd.server_close()
