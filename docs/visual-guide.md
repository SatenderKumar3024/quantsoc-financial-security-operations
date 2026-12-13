# Visual intelligence guide

[Home](../README.md) · [Offline replay source](replay.html)

The screenshot gallery contains actual Chromium captures of the running application with synthetic inputs. The release workflow saves PNGs in docs/screenshots; unlike Actions artifacts these are versioned in Git. The standalone replay HTML is produced by Python from actual engine states, with no token or network required. Open locally in a browser (GitHub source viewer does not execute HTML).

| View | Visual interpretation |
|---|---|
| Command centre | Counts, category shares, event disposition flow and occupied-minute buckets |
| Asset intelligence | Treemap area = stored event volume, not assessed risk |
| Incident investigation | Linked records and exact entity correlation; severity is policy, not probability |
| Evidence audit | Matching digests vs mismatches and chronological audit records |
| Event explorer | Latest 100 rows, filter by source or search |
| Rules | Runtime rule catalog and alert/no-alert totals |
| Architecture | Processing boundaries; no unimplemented services represented as live |
| Simulation | Recorded engine responses or actual local execution, depending on mode |

![Integration dataflow](assets/integration.svg)

![Trust boundaries](assets/trust-boundaries.svg)
