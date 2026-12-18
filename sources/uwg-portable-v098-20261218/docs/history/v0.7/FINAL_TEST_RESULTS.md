# Final Test Results — V0.7

Executed 2026-12-01 in the repository virtual environment.

| Check | Result |
|---|---|
| `python -m compileall -q worldgraph scripts tests` | PASS |
| `python -m pip check` | PASS — no broken requirements |
| Standard pytest suite | PASS — 65 passed, 1 skipped (network test opt-in) |
| Network-enabled pytest suite (`WORLDGRAPH_LIVE_TESTS=1`) | PASS — 66 passed |
| V0.7 live confrontation script | PASS — four sources retrieved; agreement candidate and context difference; restart verified |
| V0.7 cumulative alignment script | PASS — one targeted synthetic case; baseline 0 correct candidate, enriched 1; restart persistence verified |
| `git diff --check` | PASS |

The live script outcomes are documented in `artifacts/v07_live_confrontation.json`; the synthetic comparison is `artifacts/v07_cumulative_alignment.json`. These are distinct evidence classes. No real contradiction candidate was found. The full suite includes prior regression tests; historical V0.1–V0.6 test totals are not substituted for this run.

HTTP revision-history route is covered by a loopback integration test in the standard suite.
