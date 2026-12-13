# Benchmark methodology

Run from repository root: python benchmarks/run.py --runs 100

The benchmark creates a fresh temporary SQLite database and replays cross-source scenarios serially. Reports elapsed seconds, event throughput, median and nearest-rank p95 scenario latency, Python version and platform. Includes transaction and audit overhead, excludes HTTP and browser rendering. No production throughput or latency target is asserted. Repeat on stated hardware, retain raw output and compare only equivalent workloads. The script does not publish precomputed numbers.
