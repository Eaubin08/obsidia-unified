# Final test results V0.12

- Python compile: **PASS**, `python -m compileall -q worldgraph scripts tests`.
- Full suite: **115 passed, 1 skipped, 0 failed** using the project venv.
- V0.11 historical baseline: 105 passed, 1 skipped; comparison is historical, not a separately rerun baseline. Net suite additions are 10 tests; full current run includes all tests present.
- V0.12 dynamic exploration targeted tests: 10 passed (included in the full suite).
- Live acquisitions: 8/8 final domain/provider calls returned UWG `status=ok`, no request errors; not part of pytest and not a semantic accuracy test.
- Held-out planning prompts: 20/20 plans produced; planning only, synthetic prompt set, no answer accuracy evaluation.
- A/B retrieval: baseline 0 retrieved graph records; enriched 50 (request cap); provenance IDs 0 vs 2; path candidates 12 vs 28; method candidates 8 vs 8; gaps 1 vs 1. Accuracy is unmeasured.
- C/D/E comparative configurations: not run, no safe toggle API exists.
- Test fixtures are synthetic unless the line explicitly says live acquisition.

