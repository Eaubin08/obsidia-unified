# Final Test Results — V0.8

## V0.10

See `FINAL_TEST_RESULTS_V0.10.md`: final full suite **90 passed, 1 skipped in 12.26s**; compileall successful; dependency check successful; canonical `python -m worldgraph` CLI subprocess successful; optional loopback HTTP integration passed; six archive attachments verified against manifest. New native-memory scenarios used synthetic data only. This does not constitute a real-world semantic efficacy test.

Final campaign executed in the project virtual environment after V0.8 code changes.

| Check | Result |
|---|---|
| `python -m compileall -q worldgraph scripts tests` | TESTED_PASS |
| Standard pytest regression + V0.8 suite | TESTED_PASS — 75 passed, 1 skipped |
| Existing V0.7 live-network opt-in suite (`WORLDGRAPH_LIVE_TESTS=1`) | TESTED_PASS — 76 passed |
| `python -m pip check` | TESTED_PASS — no broken requirements |
| `git diff --check` | TESTED_PASS |
| CLI `worldgraph status` | TESTED_PASS |
| CLI canonical `ask --mode explore` structured `start` | TESTED_PASS |
| Package version import | TESTED_PASS — `0.8.0` |
| V0.8 optional loopback HTTP request path | TESTED_PASS — included in pytest suite |

## Scenario outcomes

All eight functional scenarios have a corresponding passing test in `tests/test_v08_exploration.py`; all data are synthetic controlled graph fixtures except the restart/HTTP behavior, which exercises real local SQLite and loopback HTTP.

| Scenario | Test | Result |
|---|---|---|
| A — 3 documents, one declared origin | `test_v08_scenario_a_three_documents_one_known_upstream_origin` | TESTED_PASS; 3 paths, 1 declared origin, independence unverified |
| B — physical directed cycle | `test_v08_scenario_b_physical_relation_cycle_is_not_cognitive_cycle` | TESTED_PASS; relational cycle preserved and not labeled cognitive |
| C — reciprocal inquiry | `test_v08_scenario_c_reciprocity_retains_directional_meaning` | TESTED_PASS; directional candidate only |
| D — local/global change of scale | `test_v08_scenario_d_multiscale_comparison_keeps_noninvariance_explicit` | TESTED_PASS; candidate structure correspondence, no invariance claim |
| E — repeated path/blocker | `test_v08_scenario_e_repeated_path_and_blocker_reorient_without_auto_action` | TESTED_PASS; repeat flagged and options returned without execution |
| F — contradiction/refutation candidate | `test_v08_scenario_f_refutation_is_a_result_and_prior_assertion_survives` | TESTED_PASS; prior assertion retained; no truth promotion |
| G — human orientation | `test_v08_scenario_g_human_orientation_pause_and_resume_preserves_history` | TESTED_PASS; decision persisted and resumed |
| H — restart and recovery | `test_v08_scenario_h_exploration_trace_resumes_after_runtime_restart` | TESTED_PASS; SQLite close/reopen, stop reason and trace recovered |

Additional V0.8 tests cover explicit cognitive dependency-cycle classification and optional HTTP routing to the shared runtime. Tests use synthetic claims and graph structures; they are not external empirical validation. No live external source was consulted specifically for V0.8. The network-enabled count includes the existing opt-in V0.7 public Wikidata regression test.


## V0.9 final campaign

| Check | Result |
|---|---|
| `python -m compileall -q worldgraph` | TESTED_PASS |
| `python -m pip check` | TESTED_PASS — no broken requirements |
| Standard `python -m pytest -q` | TESTED_PASS — 80 passed, 1 skipped |
| Network opt-in `WORLDGRAPH_LIVE_TESTS=1 python -m pytest -q` | TESTED_PASS — 81 passed; includes real public Wikidata test |
| New doctrine/open-path tests | TESTED_PASS — 5 passed within totals |
| CLI `doctrine dimensions` | TESTED_PASS — emitted all 15 optional questions |
| CLI `doctrine methods "balance exponentielle"` | TESTED_PASS — retrieved sourced method candidate and limitations |
| CLI status registry | TESTED_PASS — new doctrine and open-path capabilities registered |
| Archive manifest | TESTED_PASS — 6/6 attachment SHA-256 values match; no damaged ZIP member |
| New HTTP doctrine routes | TESTED_PASS — GET dimensions and POST method lookup exercised over loopback |
| Combined V0.9 real-source cumulative scenario | IMPLEMENTED_NOT_YET_EXERCISED — V0.8 scenario suite regressed; no new combined live journey |

The first V0.9 campaign found a missing `json` import. The next campaign found doctrinal source references inflating V0.4 acquired-source counts. Both defects were corrected; the reported final suite is the subsequent clean run. Live-source success pertains only to the existing Wikidata public endpoint regression, not to the archived doctrinal documents.

## V0.11 final campaign

Final campaign complete: 105 passed, 1 skipped. V0.11-specific activation suite: 15 passed, including canonical Python/CLI, optional loopback HTTP, refusal of implicit acquisition, and persistence restart. No live external acquisition was run.

## V0.11 final validation

- Editable install: TESTED_PASS, package 0.11.0.
- `pip check`: TESTED_PASS, no broken requirements.
- `compileall`: TESTED_PASS.
- Full suite: TESTED_PASS, 105 passed and 1 skipped.
- V0.11-specific scenarios: 15 tests passed within the suite; the final focused count is 15.
- Canonical `python -m worldgraph` activation entry: TESTED_PASS; empty-graph response remained partial and made no knowledge claim.
- Explicit no-implicit-acquisition refusal: TESTED_PASS.
- External factual scenario coverage: PARTIAL/BLOCKED as described in `REAL_KNOWLEDGE_SCENARIOS_REPORT_V0.11.md`; no live network run.
- `git diff --check`: TESTED_PASS.

See `FINAL_TEST_RESULTS_V0.11.md` for scope and test-data classification.
