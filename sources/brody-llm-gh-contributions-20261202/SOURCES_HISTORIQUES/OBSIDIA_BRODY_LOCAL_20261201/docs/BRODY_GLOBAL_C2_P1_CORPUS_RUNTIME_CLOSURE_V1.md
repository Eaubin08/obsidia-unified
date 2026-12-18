# Brody Global C2 — P1 Morphological Corpus Runtime Closure

**Mode:** isolated build and targeted regression after workstation restart  
**Governance:** KX108_ONLY / MEMORY_WRITE_HOLD / NON-FREEZE  
**Verdict:** `C2_P1_CORPUS_RUNTIME_CLOSED` — isolated, explicitly configured runtime path; deployment remains out of scope.

## 1. Reprise and preservation

The workstation restarted during the C2 build. The isolated Monde worktree remained at detached HEAD `4f1a02be835caf9f58f7940ec188ce154c05a939`. The Brody clone remained on `codex/brody-p6-r1-resource-audit-20261106`, HEAD `05a92f0bcf1ab3570d73d2e5fa715d325cc0e133`.

At resumption, the existing Monde changes were present and stable. The pre-existing modified `apps/obsidia_api/routes/brody.py` and other untracked convergence files were preserved. The only additional edit after resumption was the test fixture cleanup in `monde/tests/test_lexical_corpus_runtime_config.py`, changed to reset the current thread-local `conn_identity` field after the connector cache began tracking verified database identity.

The three modified linguistic manifests in the Brody clone were not edited. `lexicon.db` was not edited. No service was started or restarted; no active Brody/Monde process or `robocopy` process was found. OneDrive was left untouched. The report target did not exist before creation.

`F:` was not mounted after restart. The USB path therefore was not accessed in this resumed phase. No file was copied to or from USB, and no USB path was written. Earlier USB integrity results remain historical evidence and were not re-run.

## 2. Corpus identity used after restart

Because `F:` was unavailable, validation used the already-present fixed-disk database in the Brody clone. It was not copied during this mission.

| Item | Observed value |
|---|---|
| Configured test path | `C:\Users\Aubin\source\obsidia-brody\data\linguistic_corpus\lexicon.db` |
| Size | 555,843,584 bytes |
| Database SHA-256 | `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd` |
| Pin SHA-256 | `6469f8f7dc042e18370234f1408b74db71232d967558bf566acab07b36d2dc76` |
| Manifest SHA-256 | `acf8d833e20e74f10476a47836e6517e26d3cc5db25ab57a0f7e49e229988bc1` |
| Ingestion report SHA-256 | `98972d3ba350937b2647e05b4717f6a08d505b4e857f3a936acab7b984acb38d` |

Post-test hashes and file size matched the values above; the database timestamp remained `2026-10-17 09:38:26`. No `lexicon.db-wal`, `lexicon.db-shm`, or `lexicon.db-journal` sidecar was present. These checks establish the identity of the local test input; they do not establish current USB availability.

## 3. Runtime configuration and behavior

The isolated Monde connector now accepts `BRODY_LEXICAL_CORPUS_PATH`, read when the corpus module is imported. It is optional and has no hard-coded USB path. If absent, the existing worktree-local default is used. A supplied relative path is rejected; an invalid or unavailable configured resource fails closed and does not silently fall back to another corpus.

For the configured external path, the connector verifies the pinned database SHA, size, pin, manifest, and ingestion report before use. SQLite opens with `mode=ro&immutable=1`; the connector also sets `PRAGMA query_only=ON`. The shared P1 consumer uses the same periphery connection instead of opening a second database path. A failed or changed identity closes the cached connection; its cache key includes resolved path, database SHA, and pin SHA.

When the corpus is not `READY`, the P1/P6 advisory reports `HOLD` with `P1_LEXICAL_CORPUS_UNAVAILABLE`. Existing candidate material is retained, and the advisory remains consultative (`verified_fact=false`). When the configured database is ready, the real morphology lookup for `suis` retains the competing lemmas `suivre` and `être`; it does not select a single interpretation. The route’s `final_answer` remains separate from the advisory payload.

The environment variable must be set in the process environment **before importing** the corpus module. No service-launch profile was changed and no live service was deployed. This is a reproducible configuration contract for the isolated runtime, not evidence that an active Monde service currently has the variable configured.

## 4. Changes in the isolated Monde worktree

Build changes already present before the restart:

- `periphery/language/lexical_corpus.py` — optional path configuration, strict corpus identity validation, read-only connection, cache invalidation by verified identity, fail-closed behavior.
- `app/semantic/lattice/lexical_corpus.py` — P1 lookup reuses the shared periphery connection.
- `apps/obsidia_api/p1p6_advisory.py` — corpus readiness and provenance are propagated; unavailable morphology yields `HOLD`.
- `tests/test_brody_p1p6_advisory.py` — ready and unavailable corpus outcomes.
- `tests/test_lexical_corpus_runtime_config.py` — configuration, identity, lookup alternatives, read-only behavior, refusal paths, and advisory provenance.

After restart, the test fixture cleanup was aligned with `_local.conn_identity`. `apps/obsidia_api/routes/brody.py` was already modified in the isolated convergence worktree and was not edited as part of the post-restart cache fix. No source in Studio, JarJar, SENS, B6/B7, or KX108 was changed.

## 5. Tests and results

All test commands used `pytest -p no:cacheprovider`; the Monde and Brody roots were explicitly added to `PYTHONPATH` because the Windows `pytest.exe` launcher did not otherwise expose those worktree roots.

| Worktree and tests | Configuration | Result after resumption |
|---|---|---:|
| Monde: `tests/test_lexical_corpus_runtime_config.py`, `tests/test_brody_p1p6_advisory.py` | `BRODY_LEXICAL_CORPUS_PATH` set to the already-present, SHA-verified local database | **14 passed, 0 failed** |
| Monde: same two test files | Corpus path unset | **12 passed, 0 failed, 2 skipped**; skips require a configured external corpus |
| JarJar: `tests/test_c3_isolated_orchestration.py`, `tests/test_p1p6_advisory_trace.py` | Verified local corpus path and local FreeDict test resource configured | **9 passed, 0 failed** |
| Brody: `tests/integration_cognition/test_c4b1_public_editorial_integration.py` | Isolated regression only | **6 passed, 0 failed** |

The distinct post-resumption regression set therefore produced **29 passed / 0 failed**, plus the separate no-corpus run with 12 passed and 2 expected skips. FastAPI/Starlette emitted a deprecation warning about the `httpx` test client; it did not affect results.

The first post-restart invocation of Monde and Brody tests failed during collection because the launcher omitted the project root from imports. Re-running with explicit `PYTHONPATH` collected and passed the tests; this was an invocation environment issue, not a product-code failure. JarJar’s project test configuration already supplied its import path.

The pre-restart baseline of **30 PASS / 0 FAIL** is retained as historical session evidence, not counted as a new execution. Earlier pre-restart runs are likewise not added to the post-restart totals.

## 6. What is demonstrated and what remains held

**Demonstrated in isolation:**

- The existing P1 morphology consumes the configured, identity-verified database through a shared connector.
- The two real `suis` analyses (`suivre`, `être`) are preserved as alternatives.
- SQLite access is read-only and the external path uses immutable mode.
- Missing, invalid, inaccessible, or changed corpus identity produces a fail-closed unavailable/HOLD result.
- The advisory carries source identity and corpus provenance without promoting lexical data to verified fact or changing the user-facing answer.
- Targeted JarJar and public editorial regressions passed after the change.

**Still HOLD:**

- `F:` is unavailable after restart, so the USB package could not be revalidated or used in this phase. The exact-content local database was used instead.
- No active Monde service was configured or deployed with `BRODY_LEXICAL_CORPUS_PATH`; no active runtime behavior is claimed.
- Studio’s independent deployment-root guard remains HOLD. No Studio code or checkpoint was changed.
- No global P5/P6 campaign was run; only the targeted suites listed above were executed.

## 7. Next lot

The multichantier register identifies C5 (Studio E11/editorial) after C2–C4. C5 remains a separate Studio worktree task and must retain its historical checkpoint HOLD; it is not a dependency for the isolated C2 closure.

**Next technical action:** begin the existing C5 Studio E11/editorial lot in its isolated Studio worktree, preserving the checkpoint gate and without changing the active runtime.

`KX108_ONLY — MEMORY_WRITE_HOLD — NON-FREEZE`
