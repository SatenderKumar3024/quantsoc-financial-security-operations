# Architecture and threat model

## Trust boundaries
Synthetic producers -> authenticated HTTP adapter -> SQLite transaction boundary -> deterministic rules -> incident state machine -> analyst/approver interface. Separate bearer tokens represent test identities, not organizational independence. Secrets are not persisted in the repository.

| Threat | Control | Residual risk |
|---|---|---|
| Producer impersonation | Source-bound random token | Token theft; no TLS in local-only demo |
| Duplicate events | Unique event ID and canonical equality | Replay with new identifiers |
| Invalid data | Exact schema and UTC validation | Valid but false source claims |
| Incorrect correlation | Entity equality, rule pair, 300-second window | Entity collision and missed links |
| Unauthorized containment | Role and state checks | Local operator controls both identities |
| Evidence modification | SHA-256 recomputation before approval | Database attacker can replace evidence and digest |
| Resource exhaustion | Request body limit and bounded dashboard | No distributed rate limiter or retention policy |
| UI injection | textContent, CSP | Inline JS permitted by demo CSP |

## Correlation semantics
Every recognized event creates an alert; related TradeShield identity anomalies and ModelFortress release denials are grouped on exact shared entity ID and a five-minute absolute event-time window if the earlier incident is still open/investigating. MarketSentinel and infrastructure signals are standalone cases. No causal inference is claimed. Late events can correlate inside the window; no historical reprocessing is performed.

## Evidence and response
SHA-256 covers canonical normalized event JSON, not the original HTTP byte stream. Audit is append-oriented at application level, not externally tamper-evident. Approval verifies associated event digests. Containment/recovery are state changes only; no actual trading or infrastructure action is executed.

## Acceptance
Run unittest suite. Exercise the browser workflow with distinct analyst and approver tokens. Confirm that evidence counts, state transitions and audit rows agree. No performance benchmark is asserted.

## v1.1 visual architecture

![System architecture](assets/architecture.svg)

![Incident lifecycle](assets/incident-lifecycle.svg)

![Evidence](assets/evidence-chain.svg)

Analytics queries aggregate all persisted records by source, severity and state. Event, incident and audit lists are bounded to 100 items. The time series represents the latest 60 occupied UTC observation-minute buckets, not a continuous minute grid. Evidence checks in the UI cover the returned incidents. Scenario replay uses synthetic source fixtures, not actual earlier project integrations. The UI polls every three seconds only when enabled. See [capabilities](capabilities.md).
