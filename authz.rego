package authz

import future.keywords.if
import future.keywords.in

# Default deny
default allow := false

# Allow if the SPIFFE ID matches the allowed list
allow if {
    input.spid in allowed_workloads
}

# List of allowed SPIFFE IDs
allowed_workloads := {
    "spiffe://example.org/my-workload",
    "spiffe://example.org/trusted-service",
    "spiffe://example.org/python-agent",
}
