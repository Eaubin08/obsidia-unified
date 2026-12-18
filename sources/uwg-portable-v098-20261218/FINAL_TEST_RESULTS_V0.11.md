# Final Test Results V0.11

Campaign completed in the project virtual environment on 2026-12-01. Results below are observed; no live network acquisition was run.

| Check | Result |
|---|---|
| Editable package install | TESTED_PASS â€” `universal-world-graph==0.11.0` |
| Dependency integrity | TESTED_PASS â€” `pip check`, no broken requirements |
| Python compilation | TESTED_PASS â€” `python -m compileall -q worldgraph` |
| Full standard suite | TESTED_PASS â€” 105 passed, 1 skipped |
| V0.11 activation scenarios | TESTED_PASS â€” 15 tests within full suite |
| Canonical Python API | TESTED_PASS â€” covered by V0.11 test |
| Canonical `python -m worldgraph` | TESTED_PASS â€” activation request returned partial with empty graph, correctly no claims |
| Optional loopback HTTP activation | TESTED_PASS â€” `/v1/memory/activate` returned the requested graph records |
| Explicit external URL refusal | TESTED_PASS â€” activation rejects URLs without fetching |
| SQLite close/reopen | TESTED_PASS â€” V0.11 scenario L |
| `git diff --check` | TESTED_PASS â€” no whitespace errors in tracked diff |
| Four domain scenario run | PARTIAL â€” 3 local doctrinal lookups, 0 physical records; not external empirical coverage |

The 15 V0.11 tests comprise scenarios A-L, canonical Python/CLI invocation, explicit refusal of implicit acquisition, and optional HTTP activation. Synthetic graph data is used for A-L and is not empirical evidence. Local doctrine scenarios are reported separately in `REAL_KNOWLEDGE_SCENARIOS_REPORT_V0.11.md`.

Skipped test remains skipped as configured by the existing suite; no claim is made that the skipped check passed.

