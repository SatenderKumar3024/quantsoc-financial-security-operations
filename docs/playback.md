# Event-by-event visual processing — v1.4

[Home](../README.md) · [Offline replay source](replay.html)

## Previous gaps
The v1.3 auto-refresh button only read a snapshot; replay delivered a complete batch in one request. Its offline HTML switched finished snapshots, with no event cursor. A minute-bucket chart appeared unchanged for events arriving within one minute. The new control panel separates execution, observation and recorded playback.

## Actual authenticated mode
1. Run python -m quantsoc.server. Enter the analyst token and connect.
2. Select Mixed stream (15 deliveries), Prepare / restart, then Play.
3. Pause, step, resume or select interval (0.5, 1 or 2 seconds). The progress bar counts deliveries, including a deliberate duplicate; persisted event count excludes duplicates.
4. Each step is an actual API call to the local Python engine. The ingestion result drives the stage trace: source/schema accepted, deduplication, rule outcome, case created/correlated/skipped. Engine latency is measured around ingest, excluding HTTP and rendering.
5. Watch cumulative event/alert counts, 30-second rolling observation buckets, event stream, source charts, case and evidence views. Prior runs remain stored.
6. Auto refresh independently reads state once a second; it does not generate traffic. A separate authenticated producer can submit events to /api/events.
7. Pause stops new playback requests; an already dispatched step may finish. Browser closure stops further steps. A new run does not delete cases. Cursor retry returns the cached result rather than advancing twice. Sixteen in-memory playback runs retained; server restart loses cursors, not stored records.

## Offline mode
Open docs/replay.html as a local file in a browser. No token or network is required. The builder runs the same engine against temporary databases and embeds actual state frames and measured stage outcomes. Play/step changes the recorded frame; no new Python execution, no live market feed, and no response authorization. Scenario lab also loads completed workflow and actual upstream import snapshots. Observed timestamps remain those of the capture.

## Test evidence
- tests/test_playback.py: sequence counts, duplicates, cursor rejection, rolling buckets and event-type-specific correlation.
- tests/test_live_http.py: authorized/unauthorized step endpoints and retry semantics.
- tests/browser.mjs: real backend, pause/resume, progress, graph updates and independent producer polling.
- tests/offline.mjs: file:// playback, upstream snapshot selection, read-only actions and zero HTTP requests.
- docs/screenshots/live-processing.png and offline-replay.png: committed actual Chromium screenshots after CI succeeds.

No live brokerage, real-world containment, or always-on processing is implemented. This is a bounded local simulation with an independently usable offline visual replay.
