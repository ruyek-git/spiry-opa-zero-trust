# server.py
from http.server import BaseHTTPRequestHandler, HTTPServer
from spiffe.workloadapi.workload_api_client import WorkloadApiClient
import requests
import json

class MyHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        # Step 1: Fetch the server's SPIFFE ID
        server_spiffe_id = self.fetch_spiffe_id()
        print(f"Server SPIFFE ID: {server_spiffe_id}")

        # Step 2: Extract client's SPIFFE ID from the mTLS certificate
        client_spiffe_id = self.extract_client_spiffe_id()
        print(f"Client SPIFFE ID: {client_spiffe_id}")

        # Step 3: Query OPA to check if the client is authorized
        if self.check_access(client_spiffe_id):
            self.send_response(200)
            self.send_header("Content-type", "text/plain")
            self.end_headers()
            self.wfile.write(b"Hello, authorized client!")
        else:
            self.send_response(403)
            self.send_header("Content-type", "text/plain")
            self.end_headers()
            self.wfile.write(b"Access denied: Unauthorized client.")

    def fetch_spiffe_id(self):
        """Fetch the server's SPIFFE ID using the SPIRE Workload API."""
        client = WorkloadApiClient("unix:///tmp/spire-agent/public/api.sock")
        context = client.fetch_x509_context()
        return context.default_svid.spiffe_id

    def extract_client_spiffe_id(self):
        """Extract the client's SPIFFE ID from the header."""
        return self.headers.get('X-Client-Spiffe-Id', 'spiffe://example.org/client-workload')

    def check_access(self, spiffe_id):
        """Query OPA to check if the client's SPIFFE ID is authorized."""
        query = {"input": {"spid": spiffe_id}}
        try:
            response = requests.post(
                "http://localhost:8181/v1/data/authz/allow",
                json=query,
                headers={"Content-Type": "application/json"},
            )
            response.raise_for_status()
            return response.json().get("result", False)
        except requests.exceptions.RequestException as e:
            print(f"Error querying OPA: {e}")
            return False

def run():
    server = HTTPServer(("0.0.0.0", 8082), MyHandler)
    print("Server running on port 8080")
    server.serve_forever()

if __name__ == "__main__":
    run()
