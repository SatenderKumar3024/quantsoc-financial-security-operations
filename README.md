<div align="center">

# QuantSOC · v1.3

![QuantSOC financial security operations](docs/assets/hero.svg)

**SecureQuant Lab — Project 04 | Financial SIEM, Threat Correlation & Incident Response**

[![Regression tests](https://github.com/SatenderKumar3024/quantsoc-financial-security-operations/actions/workflows/tests.yml/badge.svg)](https://github.com/SatenderKumar3024/quantsoc-financial-security-operations/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB)
![Scope](https://img.shields.io/badge/Data-Synthetic-0D9488)

[Architecture](docs/architecture.md) · [Integration](docs/integration.md) · [Security](docs/security.md) · [Visual guide](docs/visual-guide.md) · [Capability matrix](docs/capabilities.md) · [Demo walkthrough](docs/demo-storyboard.md) · [Benchmark protocol](docs/benchmark.md)

</div>

> Executable local defensive laboratory. No real trading, external containment, live data or production certification. MarketSentinel and TradeShield synthetic outputs are consumed through pinned, tested export adapters. ModelFortress is represented by a synthetic fixture; no live service integration.

## 01 · Command centre and visual intelligence

![Eight workspaces](docs/assets/intelligence-map.svg)

| Workspace | Functional interaction |
|---|---|
| Command centre | Database-wide event, alert and incident totals; source and status bars, severity donut, minute activity, event disposition Sankey |
| Event explorer | Source filter and free-text search over latest 100 events |
| Detection | Runtime rule inventory, alert/no-alert count and correlation explanation |
| Incident centre | Severity filter, interactive evidence relationship diagram, lifecycle timeline, role-controlled transitions |
| Evidence and audit | Digest verification status, audit table, JSON snapshot export |
| Asset intelligence | Source event and distinct entity counts, intensity matrix, proportional treemap |
| Architecture | Component boundaries and trust assumptions |
| Simulation lab | Ten predefined scenarios with actual engine response |

The browser polls the running backend when live mode is enabled. Charts reflect actual persisted synthetic event state, not hardcoded KPI values.

## 02 · Actual application gallery

The release workflow writes real Chromium captures to the repository after successful tests. These are actual application screenshots of synthetic laboratory state, not UI mockups.

![Command centre](docs/screenshots/command-centre.png)

<details><summary>Asset intelligence, investigation and audit screens</summary>

![Asset intelligence](docs/screenshots/asset-intelligence.png)

![Incident investigation](docs/screenshots/incident-investigation.png)

![Evidence audit](docs/screenshots/evidence-audit.png)

</details>

**Offline replay:** [docs/replay.html](docs/replay.html) (open locally in a browser). This generated standalone file includes recorded Python engine outputs and workflow states. It cannot authorize responses. GitHub does not execute HTML in its source viewer.

## 03 · SecureQuant Lab integration

![Integration architecture](docs/assets/integration.svg)

[Source contracts and reproducibility](docs/integration.md) · [Generated upstream evidence](integrations/generated/) · [Security boundaries](docs/security.md).

The CI integration job runs the actual pinned MarketSentinel and TradeShield engines, imports their synthetic exports and tests idempotent redelivery and identity isolation. Receipts link upstream IDs to QuantSOC event IDs. ModelFortress remains a fixture until its implementation is available.

## 04 · System architecture

![Architecture](docs/assets/architecture.svg)

[Threat model and architecture](docs/architecture.md). Source-bound tokens, schema validation, normalized event digests, transaction storage, deterministic detections, cross-source entity/time correlation and role-controlled response.

## 05 · Incident investigation and evidence

![Incident state machine](docs/assets/incident-lifecycle.svg)

![Evidence integrity](docs/assets/evidence-chain.svg)

Approve requires a separate approver token and matching evidence digests. No actual external containment occurs. Local SQLite is not a tamper-proof evidence store.

## 06 · Defensive scenario coverage

| Scenario | Expected defensive outcome |
|---|---|
| Correlation | Two alerts linked to one critical case |
| Market | Standalone market surveillance case |
| Identity | Standalone identity case |
| Model | Standalone rejected release case |
| Availability | Standalone infrastructure case |
| Benign | No alerts |
| Duplicate | Second delivery not counted |
| Unrelated | Two distinct cases |
| Outside window | Two distinct cases |
| Mixed | Four alerts, three cases from five events |

[Walkthrough](docs/demo-storyboard.md) · [Acceptance matrix](docs/capabilities.md)

## 07 · Run locally

Python 3.11+; standard library only. Authenticate Git before cloning this private repository.

~~~bash
git clone https://github.com/SatenderKumar3024/quantsoc-financial-security-operations.git
cd quantsoc-financial-security-operations
python -m unittest discover -s tests -v
python -m quantsoc.server
~~~

Open http://127.0.0.1:8765. The terminal prints randomly generated local test tokens; enter the analyst token, connect, open Simulation lab, execute Mixed, then investigate a case. Enter the separate approver token when approving. Restart generates new tokens unless configured. SQLite state persists; use a separate QUANTSOC_DB path for a fresh demonstration. No GitHub Pages deployment is asserted for this private repository.

Docker: `docker compose up --build` (tokens printed in container logs; host port binds to loopback). Use only local test data.

## 08 · Repository structure

~~~text
quantsoc/                 Python engine, HTTP adapter, interactive dashboard
tests/                    Core, scenario, HTTP and browser tests
docs/assets/              Seven scalable vector architecture diagrams
docs/                     Architecture, coverage, walkthrough, benchmark protocol
benchmarks/               Reproducible local measurement script
integrations/             Pinned upstream adapters, generated exports and receipts
scripts/                  Offline replay builder
docs/screenshots/         Permanent Chromium screenshots (generated)
.github/workflows/        CI checks
Dockerfile / compose.yaml Local container setup
~~~

## 09 · Configuration and API

Environment variables: QUANTSOC_DB, QUANTSOC_PORT, QUANTSOC_ANALYST_TOKEN, QUANTSOC_APPROVER_TOKEN, QUANTSOC_TRADESHIELD_TOKEN, QUANTSOC_MODELFORTRESS_TOKEN, QUANTSOC_MARKETSENTINEL_TOKEN, QUANTSOC_INFRASTRUCTURE_TOKEN. Tokens must be distinct and at least 24 characters. QUANTSOC_HOST defaults to loopback; do not expose this demo publicly.

- GET /api/state: authenticated analyst/approver snapshot.
- POST /api/events: source token and exact event schema (event_id, source, event_type, event_time UTC ISO, entity_id, asset_id, synthetic=true).
- POST /api/replay: analyst, JSON {"scenario":"mixed"}.
- POST /api/transition: role-authorized incident_id and action.

## 10 · Engineering evidence and limitations

[CI workflow runs](https://github.com/SatenderKumar3024/quantsoc-financial-security-operations/actions) · [Benchmark protocol](docs/benchmark.md). Run `python benchmarks/run.py --runs 100` to measure your hardware. No unmeasured accuracy or performance claims.

No continuously connected live services or QuantSOC-trained ML/UEBA, external evidence checkpoint, SSO, production TLS, distributed ingestion, rate limiting, retention automation, organizational independence or external remediation. See the capability matrix for precise boundaries. A synthetic alert is not proof of financial misconduct.

References: [NIST SP 800-61r3](https://csrc.nist.gov/pubs/sp/800/61/r3/final), [OCSF](https://github.com/ocsf/ocsf-schema), [Sigma](https://github.com/SigmaHQ/sigma), [OpenTelemetry log model](https://opentelemetry.io/docs/specs/otel/logs/data-model/). Engineering references, not claims of conformance.

**Author: Satender Kumar · Cybersecurity × AI × Quantitative Finance**

### Browser verification
The CI browser job executes the actual dashboard in Chromium, tests the unauthorized and authorized approval path, and captures command-centre, asset, incident and audit screenshots as an Actions artifact. See [Actions](https://github.com/SatenderKumar3024/quantsoc-financial-security-operations/actions). The browser test requires Playwright only in CI or a test environment; the application itself remains standard-library-only.
