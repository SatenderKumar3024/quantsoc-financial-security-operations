# QuantSOC | SecureQuant Lab — Project 04
Financial security operations, SIEM, cross-system correlation and authorized incident response.

**Status:** Runnable local laboratory MVP. All events and response actions are synthetic; no broker or production connections. No claims of certification or production readiness.

## Quick start
Python 3.11+; no third-party packages required.
```bash
python -m quantsoc.server
```
Open http://127.0.0.1:8765 and enter your local analyst token. On first launch the server generates random local-only tokens and prints them in the terminal. Use the replay control to ingest a TradeShield and ModelFortress event, inspect the resulting incident and request containment. Enter the separate approver token to authorize or reject a simulated response. Restarting generates new tokens unless explicit environment variables are supplied. Data persists in SQLite.

```bash
python -m unittest discover -s tests -v
```

## Architecture
```mermaid
flowchart TD
  A[TradeShield synthetic producer] --> I[Authenticated event ingestion]
  B[ModelFortress synthetic producer] --> I
  C[MarketSentinel synthetic producer] --> I
  D[Infrastructure synthetic producer] --> I
  I --> V[Validation and deduplication]
  V --> S[(SQLite event evidence)]
  S --> R[Versioned deterministic rules]
  R --> K[Entity and time correlation]
  K --> J[Incident queue]
  J --> N[Analyst investigation]
  N --> P[Independent role approval]
  P --> X[Simulated containment]
  X --> U[Audit and resolution]
```

## Implemented scope
- Source-bound ingestion credentials, JSON input validation, UTC timestamps, 16 KiB HTTP body limit, duplicate conflict detection.
- Exact cross-source identity correlation within five minutes for predefined lab signals; other sources generate standalone alerts. Correlation is not proof of compromise.
- Persistent event, alert, incident, evidence and audit records; atomic updates; SHA-256 evidence checks.
- Deterministic analyst/approver state machine; only a simulator action is recorded.
- Browser dashboard with metrics derived from the database, event list, incident evidence and state transitions.
- Regression tests, optional Docker build and architecture/threat documentation.

## Configuration
Environment variables: QUANTSOC_DB (default quantsoc.db), QUANTSOC_PORT (default 8765), QUANTSOC_ANALYST_TOKEN, QUANTSOC_APPROVER_TOKEN, QUANTSOC_TRADESHIELD_TOKEN, QUANTSOC_MODELFORTRESS_TOKEN, QUANTSOC_MARKETSENTINEL_TOKEN, QUANTSOC_INFRASTRUCTURE_TOKEN. Supply distinct strong tokens. The server binds to loopback by default; QUANTSOC_HOST may override inside a local container. Do not expose this demo to the internet.

## API
GET /api/state (analyst or approver), POST /api/events (source token), POST /api/replay (analyst), POST /api/transition (role-dependent). Bearer authentication. POST bodies are JSON. Event fields: event_id, source, event_type, event_time (UTC ISO timestamp), entity_id, asset_id, synthetic=true. Replay generates the predefined correlation scenario. See docs/architecture.md for trust assumptions and limits.

## Limitations
This is a local single-process SQLite laboratory, not a production SIEM. Source integrations are simulated, no live feed, distributed queue, organizational separation, TLS termination, external evidence checkpoints, SSO, ML detectors, or active remediation. Local operators can alter database files; digest verification alone does not establish authenticity. Do not infer actual financial misconduct from synthetic events. For production, independent review, durable queueing, retention, security hardening and load testing are required.

## References
- https://csrc.nist.gov/pubs/sp/800/61/r3/final
- https://github.com/ocsf/ocsf-schema
- https://github.com/SigmaHQ/sigma
- https://opentelemetry.io/docs/specs/otel/logs/data-model/

These are engineering references, not conformance claims.
