# Security assurance and operating boundaries

This repository is a local synthetic SIEM/SOAR lab, not a broker gateway. Source producers authenticate through dedicated bearer tokens. Analysts request, approvers authorize, and the state machine never sends orders or external isolation commands. Local CLI import is a separate trusted-operator path. See [architecture](architecture.md), [integration](integration.md) and [capabilities](capabilities.md).

| Boundary | Control | Residual risk |
|---|---|---|
| HTTP producer | Source-bound token, bounded JSON, exact schema | Local cleartext transport; no internet exposure |
| Ingest transaction | ID uniqueness, canonical SHA-256 | A privileged database operator can rewrite both |
| Cross-source correlation | Exact shared entity and time window | Matching is not causation; no real identity resolution |
| Case transition | Role and state validation | Test operator controls both roles |
| Approval | Verify linked evidence digest | Not external signatures or independent chain of custody |
| Offline replay | Recorded snapshots only, no server actions | Not an authentication or authorization boundary |
| CI screenshots | Synthetic state; fake local test tokens | Generated visuals are not production telemetry |

Report issues through the repository's private issue tracker or owner. Never upload credentials, real account identities, live order records or sensitive logs.
