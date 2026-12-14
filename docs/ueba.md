# Behaviour analytics — v1.6

## Synthetic model protocol
Two independent Isolation Forests (trader and service), 40 trees per role, 32 observations per tree, height cap 5. Four input features: request count, denied fraction, sensitive access count, session duration. 320 normal training windows and 400 separate normal validation windows per role. Threshold is the empirical 98th percentile of validation scores; a strict greater-than comparison triggers a review. Evaluation uses 1,000 separate windows per role, 100 controlled positive labels. The deterministic baseline checks denied fraction and role-specific sensitive access count. No threshold adjustment on test results. Run `python -m quantsoc.ueba` to reproduce precision, recall, FPR and confusion counts. CI uploads JSON for both Python versions.

## Runtime and evidence
Analyst-only POST /api/ueba scores one of four fixed, local synthetic windows. GET /api/ueba permits analyst or approver evaluation reads. Anomaly scores are not calibrated probabilities. The internal detector supplies the outcome to the ingestion transaction; producer requests cannot forge a behaviour event without the analysis object. A SHA-256 digest protects each persisted analysis from undetected accidental changes. A privileged database operator can still rewrite both evidence and digest. Response approval checks the digests of associated behaviour evidence. The dashboard displays actual score, validation threshold, role training mean and evidence status. The recorded offline UI only displays the generated evaluation and cannot write a new record.

The model operates on synthetic feature windows rather than deriving features from real telemetry. The baseline means are context, not causal feature attribution. No actual employee monitoring, proof of misconduct, attack optimization, production response or real-world accuracy claim. This is not a streaming UEBA service.

## v2 audit correction

The v1 historical test (seeds 500/510) found trader forest recall 25% versus rules 82%, service forest recall 7% versus rules 73%. The new rule OR forest policy keeps the existing rule decisions and selects an additional forest threshold using 2,000 labelled validation windows per role (seeds 400/410) under a 2% validation FPR budget. Fresh frozen test seeds 600/610 compare legacy forest, unchanged rules and hybrid. If no complementary forest signal meets the budget, the rule-only fallback remains valid. Report actual incremental recall and FPR; target 85% recall and at most 2% FPR is a research target, not a guaranteed result. No use of the historical test data for tuning. Runtime emits rule_alert and ml_alert independently; the incident decision is their logical OR.

### Fresh test results (run 49232461850)

| Role | Legacy forest recall | Rules recall | Hybrid recall | Hybrid FPR | Incremental recall vs rules |
|---|---:|---:|---:|---:|---:|
| Trader | 24% | 81% | 82% | 0.889% | +1 pp |
| Service | 5% | 70% | 72% | 2.000% | +2 pp |

The incremental ML benefit is small: 3 additional positives and 26 additional false positives over rule-only across 2,000 fresh windows. Neither role meets 85% recall. The hybrid is an experimental complementary review signal, not evidence of a materially superior detector. [Evaluation run](https://github.com/SatenderKumar3024/quantsoc-financial-security-operations/actions/runs/49232461850).
