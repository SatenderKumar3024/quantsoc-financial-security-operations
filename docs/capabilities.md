# Capability and acceptance matrix — v1.6

| Requirement | Implementation | Evidence |
|---|---|---|
| Authenticated ingestion and source binding | Implemented | HTTP + core tests |
| Schema, UTC, idempotency | Implemented | core tests |
| Four source types | Synthetic replay and API plus pinned upstream export adapters | scenario tests |
| Deterministic rules | Nine versioned rules | Detection workspace |
| Correlation | Exact entity, 300 s, paired event types | positive and negative tests |
| Incident workflow | Analyst and approver roles | HTTP end-to-end test |
| Evidence checks | SHA-256 normalized record | modified digest regression |
| Operational dashboard | Ten interactive views, actual database counts and global playback controls | local HTTP application |
| Event search | Latest 100 events | explorer |
| Visualization | Source/state bars, severity donut, minute activity, event disposition Sankey, source treemap, heat tiles, evidence graph, audit timeline | dashboard |
| Scenario laboratory | Eleven fixtures and cursor-driven playback | scenario tests and browser tests |
| Evidence export | Current authenticated snapshot, bounded records | Evidence workspace |
| Infrastructure health | Synthetic feed interruption rule | scenario |
| Production SIEM / SOAR | Excluded | local lab only |
| ML/UEBA | Role-aware 40-tree Isolation Forest and rules baseline; four synthetic scoring scenarios | independent evaluation, HTTP, unit and browser tests |
| External tamper-evident audit | Not implemented | local SQLite trust limitation |
| Real response, market or broker connection | Excluded | simulation only |
| GitHub Pages | Not deployed | private repository; local and generated offline replay |
| Benchmarks | CI smoke measurements; no production claim | benchmark script |

MarketSentinel, TradeShield and ModelFortress are integrated through tested offline export contracts. They are not continuously connected services. ModelFortress is integrated through the actual pinned verification engine with clean and modified release fixtures. New results are established by the v1.6 CI run.

Browser regression and screenshot capture: tests/browser.mjs and the Actions browser job. Results are established by workflow execution, not this document.

Version 1.3 adds source-specific integration receipts, persistent screenshot gallery and offline recorded replay. See [integration](integration.md) and [visual guide](visual-guide.md). The release workflow validates and publishes generated evidence only after all jobs succeed.

## Verified release evidence

[GitHub Actions run 49151615056](https://github.com/SatenderKumar3024/quantsoc-financial-security-operations/actions/runs/49151615056): 19 Python tests per supported version, Chromium browser test, upstream integration and permanent evidence publication all succeeded. The upstream fixture produced 14 events, 8 alerts and 8 separate open cases. No critical cross-source case was inferred from unverified identity labels. The [evidence commit](https://github.com/SatenderKumar3024/quantsoc-financial-security-operations/commit/2d58513266e0d3e8df4a8cd43e868211f267531a) stores actual screenshots, 16 recorded engine snapshots in the standalone HTML, and generated input exports and mapping receipts. The local authenticated dashboard was browser-tested; the generated offline HTML was built in CI but not independently browser-tested in this run.

## v1.4 visual processing acceptance

[Playback guide](playback.md): incremental execution and idempotent cursors, bounded in-memory runs, real 30-second observation buckets, stage trace, independent auto-refresh, and offline frame replay. Browser verification is required for both local and standalone modes. The previous release evidence above is retained as historical evidence, not a v1.4 result.

## v1.5 visual execution

[Visual audit](visual-audit.md): six numbered logical nodes from actual committed delivery outcomes, stage animation and inspection, history, offline seek, conventional HTML entry, interactive component atlas and responsive browser evidence. No stage-level timing claim; no public hosting. Verification status is recorded by the CI workflow and generated screenshot publication.

## Current v1.6 release evidence

[Post-merge run 49157846391](https://github.com/SatenderKumar3024/quantsoc-financial-security-operations/actions/runs/49157846391) verified 30 tests per Python version, Chromium, three-producer integration and evidence publication. The committed v1.6 snapshot contains 17 events, 9 alerts and 9 open cases. Earlier release evidence is historical. The v2 hybrid correction is measured by the new CI evaluation, not inferred from this historical snapshot.
