# client.py
from spiffe.workloadapi.workload_api_client import WorkloadApiClient
import requests
import json

def fetch_svid():
    """Fetch the client's SPIFFE SVID using the SPIRE Workload API."""
    client = WorkloadApiClient("unix:///tmp/spire-agent/public/api.sock")
    context = client.fetch_x509_context()
    return context.default_svid

def check_access(spiffe_id):
    """Query OPA to check if the client is authorized to call the server."""
    query = {"input": {"spid": str(spiffe_id)}}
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

def call_server():
    """Call the server using mTLS with the client's SVID."""
    svid = fetch_svid()
    client_spiffe_id = svid.spiffe_id
    print(f"Client SPIFFE ID: {client_spiffe_id}")

    # Check if the client is authorized to call the server
    if not check_access(client_spiffe_id):
        print("Client is not authorized to call the server.")
        return

    # Call the server using mTLS
    try:
        response = requests.get(
            "http://localhost:8082",
            headers={"X-Client-Spiffe-Id": str(client_spiffe_id)},
        )
        print(f"Server response: {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"Error calling server: {e}")

if __name__ == "__main__":
    call_server()
