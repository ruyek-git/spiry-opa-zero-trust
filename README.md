# SPIFFE + OPA Zero-Trust Demo

A minimal implementation of cloud-native zero-trust security using SPIFFE/SPIRE for workload identity and OPA for authorization.

## Architecture

```
┌─────────────┐        ┌─────────────┐        ┌─────────────┐
│   Client    │───────▶│    Server   │───────▶│     OPA     │
│  (agent.py) │        │ (server.py) │        │  (authz)    │
└──────┬──────┘        └─────────────┘        └─────────────┘
       │
       ▼
┌─────────────┐
│ SPIRE Agent │◀──── Gets SPIFFE ID
└─────────────┘
```

## What It Demonstrates

1. **SPIFFE Identity**: Every workload gets a cryptographic identity
   - Server: `spiffe://example.org/python-server`
   - Client: `spiffe://example.org/python-agent`

2. **OPA Authorization**: Centralized policy enforcement
   - Rego policy defines which SPIFFE IDs are allowed
   - Server queries OPA before granting access

3. **Zero-Trust**: Identity-based trust instead of network-based trust

## Prerequisites

```bash
# Install SPIRE
https://github.com/spiffe/spire/releases

# Install OPA
curl -L -o opa https://github.com/open-policy-agent/opa/releases/latest/download/opa_linux_amd64
chmod +x opa

# Install Python dependencies
pip install py-spiffe requests
```

## Quick Start

### 1. Start SPIRE

```bash
# Terminal 1: Start SPIRE Server
cd /opt/spire
./bin/spire-server run -config ./conf/server/server.conf

# Terminal 2: Start SPIRE Agent
./bin/spire-agent run -config ./conf/agent/agent.conf -joinToken <TOKEN>
```

### 2. Create Workload Entries

```bash
./bin/spire-server entry create \
  -spiffeID spiffe://example.org/python-server \
  -selector unix:uid:0 \
  -parentID spiffe://example.org/spire/agent/join_token/<TOKEN>

./bin/spire-server entry create \
  -spiffeID spiffe://example.org/python-agent \
  -selector unix:uid:0 \
  -parentID spiffe://example.org/spire/agent/join_token/<TOKEN>
```

### 3. Start OPA

```bash
./opa run --server --addr localhost:8181
```

### 4. Load Policy

```bash
curl -X PUT --data-binary @authz.rego http://localhost:8181/v1/policies/authz
```

### 5. Run Server

```bash
python3 server.py
```

### 6. Run Client

```bash
python3 agent.py
```

## Expected Output

**Server:**
```
Server running on port 8082
Server SPIFFE ID: spiffe://example.org/python-server
Client SPIFFE ID: spiffe://example.org/python-agent
```

**Client:**
```
Client SPIFFE ID: spiffe://example.org/python-agent
Server response: Hello, authorized client!
```

## Files

- `server.py` - HTTP server that validates client identity via OPA
- `agent.py` - Client that fetches SPIFFE identity and calls server
- `authz.rego` - OPA policy defining authorized workloads

## Why This Matters

| Traditional | Zero-Trust |
|-------------|------------|
| Static API keys | Cryptographic identities |
| Network-based trust | Identity-based trust |
| Auth logic in code | Centralized policies |
| Manual rotation | Auto-rotating credentials |

## Tech Stack

- [SPIRE](https://github.com/spiffe/spire) - SPIFFE Runtime Environment
- [OPA](https://www.openpolicyagent.org/) - Open Policy Agent
- [py-spiffe](https://github.com/HewlettPackard/py-spiffe) - Python SPIFFE library

## License

MIT
