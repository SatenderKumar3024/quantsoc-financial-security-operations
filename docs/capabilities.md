# Capability and acceptance matrix — v1.3

| Requirement | Implementation | Evidence |
|---|---|---|
| Authenticated ingestion and source binding | Implemented | HTTP + core tests |
| Schema, UTC, idempotency | Implemented | core tests |
| Four source types | Synthetic replay and API plus pinned upstream export adapters | scenario tests |
| Deterministic rules | Four versioned rules | Detection workspace |
| Correlation | Exact entity, 300 s, paired event types | positive and negative tests |
| Incident workflow | Analyst and approver roles | HTTP end-to-end test |
| Evidence checks | SHA-256 normalized record | modified digest regression |
| Operational dashboard | Eight interactive views, actual database counts | local HTTP application |
| Event search | Latest 100 events | explorer |
| Visualization | Source/state bars, severity donut, minute activity, event disposition Sankey, source treemap, heat tiles, evidence graph, audit timeline | dashboard |
| Scenario laboratory | Ten fixtures | scenario tests |
| Evidence export | Current authenticated snapshot, bounded records | Evidence workspace |
| Infrastructure health | Synthetic feed interruption rule | scenario |
| Production SIEM / SOAR | Excluded | local lab only |
| ML/UEBA | Not implemented | no fabricated scores |
| External tamper-evident audit | Not implemented | local SQLite trust limitation |
| Real response, market or broker connection | Excluded | simulation only |
| GitHub Pages | Not deployed | private repository; local and generated offline replay |
| Benchmarks | Protocol provided; no claimed numbers until executed | benchmark script |

MarketSentinel and TradeShield are integrated through tested offline export contracts. They are not continuously connected services. ModelFortress is specified in the supplied Project 03 design; no corresponding repository was found in the accessible account list at review time.

Browser regression and screenshot capture: tests/browser.mjs and the Actions browser job. Results are established by workflow execution, not this document.

Version 1.3 adds source-specific integration receipts, persistent screenshot gallery and offline recorded replay. See [integration](integration.md) and [visual guide](visual-guide.md). The release workflow validates and publishes generated evidence only after all jobs succeed.
