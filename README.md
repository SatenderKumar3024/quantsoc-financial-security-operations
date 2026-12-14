<div align="center">

# QuantSOC · v1.6

![QuantSOC financial security operations](docs/assets/hero.svg)

**SecureQuant Lab — Project 04 | Financial SIEM, Threat Correlation & Incident Response**

[![Regression tests](https://github.com/SatenderKumar3024/quantsoc-financial-security-operations/actions/workflows/tests.yml/badge.svg)](https://github.com/SatenderKumar3024/quantsoc-financial-security-operations/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB)
![Scope](https://img.shields.io/badge/Data-Synthetic-0D9488)

[Architecture](docs/architecture.md) · [Integration](docs/integration.md) · [Security](docs/security.md) · [Visual guide](docs/visual-guide.md) · [Capability matrix](docs/capabilities.md) · [Demo walkthrough](docs/demo-storyboard.md) · [Benchmark protocol](docs/benchmark.md)

</div>

> Executable local defensive laboratory. No real trading, external containment, live data or production certification. MarketSentinel and TradeShield synthetic outputs are consumed through pinned, tested export adapters. ModelFortress exports actual pinned-engine release verification outcomes; no live service integration.

## Launch · Interactive HTML and numbered visual execution

[![Visual architecture atlas](docs/assets/architecture-atlas.svg)](docs/assets/architecture-atlas.svg)

**[HTML launch page](docs/index.html)** · **[Visual explorer HTML](docs/visual-lab.html)** · [Visual review and source traceability](docs/visual-audit.md).

Open the checked-out HTML in a browser, not in GitHub's source viewer. The standalone explorer provides step-by-step recorded control outcomes, play/pause, history, previous delivery and seek. The authenticated Python application executes actual local events and exposes the same six-node explorer.

![Actual numbered visual explorer](docs/screenshots/visual-explorer.png)

## 01 · Command centre and visual intelligence

![Eight original workspaces](docs/assets/intelligence-map.svg)

| Workspace | Functional interaction |
|---|---|
| Command centre | Database-wide event, alert and incident totals; source and status bars, severity donut, rolling-second activity, event disposition Sankey |
| Event explorer | Source filter and free-text search over latest 100 events |
| Detection | Runtime rule inventory, alert/no-alert count and correlation explanation |
| Incident centre | Severity filter, interactive evidence relationship diagram, lifecycle timeline, role-controlled transitions |
| Evidence and audit | Digest verification status, audit table, JSON snapshot export |
| Asset intelligence | Source event and distinct entity counts, intensity matrix, proportional treemap |
| Architecture | Component boundaries and trust assumptions |
| Simulation lab | Eleven scenarios, event-by-event playback and actual engine response |
| Behaviour analytics | Role-aware Isolation Forest, measured rules comparison, synthetic window scoring and persisted evidence |
| Visual explorer | Six numbered control nodes, stage animation, delivery history, offline seek, interactive architecture atlas |

**Event-by-event processing (v1.4):** prepare a scenario and use Play / Pause / Step with 0.5, 1 or 2 second intervals. Each server-mode step runs the actual Python engine, commits one delivery, and updates charts, the processing trace, and the recent event stream. Auto refresh independently polls for new producer events every second. Offline mode plays previously generated frames, not new processing. [Playback guide](docs/playback.md).

## 02 · Actual application gallery

The release workflow writes real Chromium captures to the repository after successful tests. These are actual application screenshots of synthetic laboratory state, not UI mockups.

![Command centre](docs/screenshots/command-centre.png)

![Live processing](docs/screenshots/live-processing.png)

![Offline event-by-event replay](docs/screenshots/offline-replay.png)

<details><summary>Asset intelligence, investigation and audit screens</summary>

![Asset intelligence](docs/screenshots/asset-intelligence.png)

![Incident investigation](docs/screenshots/incident-investigation.png)

![Evidence audit](docs/screenshots/evidence-audit.png)

</details>

**Offline replay:** [docs/replay.html](docs/replay.html) (open locally in a browser). This generated standalone file includes recorded Python engine outputs, event-by-event frames and workflow states. It cannot authorize responses. GitHub does not execute HTML in its source viewer.

## 03 · SecureQuant Lab integration

![Integration architecture](docs/assets/integration.svg)

[Source contracts and reproducibility](docs/integration.md) · [Generated upstream evidence](integrations/generated/) · [Security boundaries](docs/security.md).

The CI integration job runs the actual pinned MarketSentinel, TradeShield and ModelFortress engines, imports their synthetic exports and tests idempotent redelivery and identity isolation. Receipts link upstream IDs to QuantSOC event IDs. ModelFortress is now included through verified release outcomes and a controlled artifact-tampering case generated from its actual Python engine.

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

Open http://127.0.0.1:8765. The terminal prints randomly generated local test tokens; enter the analyst token, connect, open Simulation lab, execute Mixed, then investigate a case. For live visualization select Mixed stream in the global playback panel, Prepare, then Play. Enter the separate approver token when approving. Restart generates new tokens unless configured. SQLite state persists; use a separate QUANTSOC_DB path for a fresh demonstration. No GitHub Pages deployment is asserted for this private repository. GitHub's HTML file viewer does not execute the application. Use the local server or open docs/replay.html in a browser.

Docker: `docker compose up --build` (tokens printed in container logs; host port binds to loopback). Use only local test data.

## 08 · Repository structure

~~~text
quantsoc/                 Python engine, HTTP adapter, interactive dashboard
tests/                    Core, scenario, HTTP and browser tests
docs/assets/              Eight scalable vector architecture diagrams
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
- POST /api/playback/start: analyst, JSON {"scenario":"stream"}; returns run ID and initial cursor.
- POST /api/playback/step: analyst, JSON {"run_id":"...","cursor":0}; processes one delivery, cursor retries return the same result.
- POST /api/transition: role-authorized incident_id and action.

## Behaviour analytics (v1.6)

Open Behaviour analytics and load measured evaluation. The role-specific 40-tree Isolation Forest uses independent seeded training, normal validation and held-out synthetic windows, with a fixed validation-derived threshold. Compare recall, precision and false-positive rate with a deterministic rule baseline. Analysts can score and record four predefined fixtures; approvers can read results only. Window evidence is stored transactionally with its digest, and external producers cannot assert behavioural outcomes. Recorded HTML supports evaluation but cannot create new records. See [methodology](docs/ueba.md).

## 10 · Engineering evidence and limitations

[CI workflow runs](https://github.com/SatenderKumar3024/quantsoc-financial-security-operations/actions) · [Benchmark protocol](docs/benchmark.md). Run `python benchmarks/run.py --runs 100` to measure your hardware. No unmeasured accuracy or performance claims.

No continuously connected live services or representative real-world UEBA validation, external evidence checkpoint, SSO, production TLS, distributed ingestion, rate limiting, retention automation, organizational independence or external remediation. See the capability matrix for precise boundaries. A synthetic alert is not proof of financial misconduct.

References: [NIST SP 800-61r3](https://csrc.nist.gov/pubs/sp/800/61/r3/final), [OCSF](https://github.com/ocsf/ocsf-schema), [Sigma](https://github.com/SigmaHQ/sigma), [OpenTelemetry log model](https://opentelemetry.io/docs/specs/otel/logs/data-model/). Engineering references, not claims of conformance.

**Author: Satender Kumar · Cybersecurity × AI × Quantitative Finance**

### Browser verification
The CI browser job executes the actual dashboard in Chromium, tests the unauthorized and authorized approval path, and captures command-centre, asset, incident and audit screenshots as an Actions artifact. See [Actions](https://github.com/SatenderKumar3024/quantsoc-financial-security-operations/actions). The browser test requires Playwright only in CI or a test environment; the application itself remains standard-library-only.

## Live processing verification

[Playback controls and precise semantics](docs/playback.md). Browser CI exercises incremental ingestion, pause/resume, separate producer delivery while auto refresh is enabled, and the standalone offline file with no network. See the actual workflow result before asserting a successful release.

## Final audit correction — UEBA hybrid v2

Historical v1 forest recall: 25% trader, 7% service; rule recall: 82% trader, 73% service. The updated runtime preserves rules as the baseline and adds only validation-selected complementary forest signals. New frozen test seeds are separate from calibration. `python -m quantsoc.ueba` and CI report actual precision, recall, FPR, incremental recall and target status. This is synthetic feature-window research, not a real incident classifier.

Roadmap: independently validated behaviour windows, externally anchored audit evidence, verified five-project integration, and reviewed public synthetic demo. The repository remains private pending an explicit visibility decision.
