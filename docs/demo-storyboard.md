# Demonstration walkthrough

1. Start server; enter analyst token. Observe initially empty database counts (or previous run state).
2. Open Simulation lab, select Mixed source activity, execute. Return to Command centre; inspect actual source, severity, lifecycle and minute-bucket charts.
3. Replay Benign negative control; stored events increase but alert count does not. Replay Duplicate delivery; result marks second delivery duplicate.
4. Replay Cross-source correlated incident. Select critical case in Incident centre. Inspect evidence relationships and timeline. Investigate, then request.
5. Attempt approve with analyst token: expected 403. Switch to approver token, connect, approve. Switch back to analyst, recover, resolve. No external action occurs.
6. Evidence & audit: inspect matching digests, export snapshot, inspect role transitions. Run unit tests for modified digest rejection.
7. Show architecture and documented limitations. Explain exact entity/time correlation and distinction between suspected activity and confirmed incident.

Expected results are fixtures, not measured production efficacy. Use a fresh temporary database for a reproducible demonstration.
