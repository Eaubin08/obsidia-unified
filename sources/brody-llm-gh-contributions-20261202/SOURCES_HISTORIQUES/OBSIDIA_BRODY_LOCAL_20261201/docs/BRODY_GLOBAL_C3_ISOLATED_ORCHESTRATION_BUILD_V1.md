# Brody Global Convergence C3 — Isolated Orchestration Build V1

**Mode:** isolated execution and targeted verification  
**Governance:** `KX108_ONLY` / fail-closed / non-freeze  
**Verdict:** `C3_ISOLATED_ORCHESTRATION_PARTIAL`

## 1. Scope and initial state

This pass exercised the isolated JarJar, Monde and Studio implementations. It did not deploy, restart, merge, commit or push anything. No request was sent to a live endpoint. The test transports connected JarJar and Studio to Monde's real FastAPI application through an in-process `TestClient`.

Observed source revisions:

| Worktree | Branch | HEAD | Pre-existing WIP preserved |
|---|---|---|---|
| Brody linguistic clone | `codex/brody-p6-r1-resource-audit-20261106` | `05a92f0bcf1ab3570d73d2e5fa715d325cc0e133` | Three corpus manifests, prior reports/evidence, and pre-existing temporary evidence directories. |
| Monde isolated | detached/worktree state | `4f1a02be835caf9f58f7940ec188ce154c05a939` | Modified Brody route and untracked P1/P6 source, tests, and evidence. |
| JarJar isolated | detached/worktree state | `8fad2f434e458f8f3aa5fb7b49240c253e7d843d` | Modified `obsidia_stack_cognition.py` and untracked `test_p1p6_advisory_trace.py`. |
| Studio main isolated | `main` | `d6901e173fef56beb9328f7500dc6c51244742d2` | Existing `.codex_test_tmp_*` directories. |

The only C3 test file added is `brody-p1p6-convergence-v0/jarjar/tests/test_c3_isolated_orchestration.py`. No producer file in Monde, JarJar or Studio was changed. This report is the only new file in the Brody clone.

FreeDict input used by the isolated Monde application was the previously verified TEI at `docs/evidence/p6_e_local_20261105/source/freedict_fra_eng.tei`, 2,691,924 bytes, SHA-256 `de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114`. The test recomputes and checks this pin before exercising the P1/P6 route.

## 2. Parcours A1 — JarJar local Brody accepts

The test runs JarJar's actual `CostAwareCognitionRouter`, `ObsidiaPreInferenceAdapter`, `ObsidiaStackCognition` and `respond_local_brody` in a subprocess. The subprocess boundary is required because the separate Monde and JarJar trees both expose a top-level `periphery` package.

Observed result: pre-inference selected `brody`; the real local adapter returned `LOCAL_BRODY_RUNTIME_PASS`; the result carried `KX108_ONLY` and `readonly=true`. The HTTP transport was patched to fail if called, and the Qwen provider was a fail-fast sentinel. Neither was invoked. This is an isolated execution of the local adapter, not evidence about the active JarJar process.

## 3. Parcours A2 — JarJar HTTP fallback to Monde P1/P6

The test sets `JARJAR_LOCAL_BRODY=0`, verifies that the local Brody adapter declines the request, and invokes JarJar's actual stack and router. Its configured transport callback carries the actual request into Monde's real `/api/brody/chat` route through `TestClient`; authentication is a synthetic test-only dependency override. The real P1/P6 advisory producer is enabled and uses the pinned FreeDict TEI.

Observed checks passed:

- JarJar pre-inference routes the input to Brody.
- The HTTP fallback reaches the real Monde handler and receives HTTP 200.
- Provider, memory-candidate and manual-apply request flags are false; Qwen is fail-fast and not called.
- Response governance remains `KX108_ONLY`, read-only, with `memory_write=false`, `emits_act=false` and `kernel_mutation=false`.
- P1/P6 produces an `AMBIGUOUS` advisory with at least three lexical candidates, uncertainties and the verified FreeDict source hash.
- JarJar preserves the complete `linguistic_advisory` in `last_trace`.

**Observed response-selection distinction / HOLD:** the HTTP response contains a non-empty `final_answer`, but JarJar's current stack selects its safe structural answer when `domain_structural_answer_available=true` and its memory dependency is `NONE`. The returned JarJar answer is not equal to the HTTP `final_answer`; it is the selected structural answer and is a prefix of the HTTP `response`. The test records this existing behavior without changing it. Consequently, the C3 requirement to extract and return `final_answer` is **not demonstrated on this request**. Changing this would alter JarJar's current answer-selection contract and was not done in this orchestration-only pass.

## 4. Parcours B — Studio Native Editorial V1/V2

The actual Studio `studio_ai.generate()` and request builder were executed for both V1 and V2. Only the network boundary was replaced: each request was sent to the real Monde route using the in-memory `TestClient`, with a synthetic test-only API key. The request retained the brief and governance flags; V1 omitted the version field and V2 sent `editorial_version=V2`.

Both responses contained `final_answer` and `linguistic_advisory`, but no `editorial_artifact`. Studio therefore refused both results with `BRODY_AUTHOR_UNPROVEN`. This is the expected fail-closed response to a chat response that does not satisfy Studio's native editorial contract. The producer/consumer path executed, but a successful editorial artifact was **not** produced; Native Editorial is not ready for end-to-end convergence with this Monde chat response.

E11 remained a distinct consumer. No E11-to-P1/P6 dependency or data transfer was introduced. C2's real E11 consumer tests were rerun separately (see §5).

## 5. Executed tests

| Run | Result | Evidence boundary |
|---|---:|---|
| New C3 orchestration file: A1, A2, Studio V1, Studio V2 | **4 passed / 0 failed** | Real JarJar, Monde and Studio functions; in-memory HTTP/auth boundaries; verified FreeDict. |
| JarJar C2 regressions: `test_p1p6_advisory_trace.py`, `test_cognition_obsidia_stack.py` | **8 passed / 0 failed** | Existing isolated stack and trace contracts. |
| Monde P1/P6: `test_brody_p1p6_advisory.py` | **7 passed / 0 failed** | Real route and pinned TEI; one Starlette/httpx deprecation warning. |
| Studio E11 focused subset | **38 passed / 0 failed / 190 deselected** | Real E11 consumer; test receipts are synthetic, not historical receipts. |
| Studio AI excluding four fixture-dependent test names | **15 passed / 0 failed / 4 deselected; 10 subtests passed** | Real `studio_ai` consumer tests without the missing historical fixture. |

The listed test runs total 72 test cases passing across these selected suites; this is not a linguistic quality score or proof of global convergence. The C3 A2 path verifies the advisory enabled. The Monde regression suite separately verifies the opt-in disabled/enabled behavior, resource absence and invalid SHA handling.

An initial broader Studio AI selection executed four tests that failed with `FileNotFoundError` for `data/experiments/internal_observation_integration_20261024/public_fixture_False.json`. These are missing historical evidence, not a confirmed producer failure. The fixture was not recreated. An initial Monde invocation also omitted the required `BRODY_TEST_FREEDICT_PATH`; it produced three environment `KeyError`s and was rerun correctly, yielding 7/7 PASS. Neither exploratory invocation is counted as a product regression.

## 6. Files and boundaries

| Area | C3 change | Result |
|---|---|---|
| JarJar | Added `tests/test_c3_isolated_orchestration.py` only | Cross-worktree orchestration tests; no producer/routing changes. |
| Monde | None | Existing isolated route and P1/P6 producer exercised unchanged. |
| Studio | None | Existing Native Editorial and E11 consumers exercised unchanged. |
| Brody clone | Added this report only | No manifest, corpus, or prior evidence changed. |

No active services were contacted or restarted. No provider call, memory write, action, KX108 change, SENS/B6/B7 change, Lexique integration, deployment, merge, commit or push occurred. The three linguistic manifests and `lexicon.db` were not modified in this pass.

## 7. Assembled and remaining capabilities

**Assembled and exercised:** local JarJar-to-Brody acceptance without HTTP/provider fallback; controlled JarJar HTTP fallback to the real isolated Monde route; optional P1/P6 advisory generation from real FreeDict; advisory preservation in JarJar's diagnostic trace; separate execution of Studio V1/V2 consumers and E11 validation.

**Still isolated or on HOLD:** returning the HTTP `final_answer` rather than JarJar's safe structural answer on the A2 scenario; successful Studio Native Editorial output from the Monde chat contract; historical Studio fixture/checkpoint evidence; any live runtime behavior; Qwen/provider behavior; active-runtime deployment.

## 8. Next functional lot

The next bounded lot is to resolve the response-selection contract at the JarJar–Monde boundary: specify whether JarJar must return Monde `final_answer` or may prefer a safe structural answer, then add a focused real-handler regression test for that chosen contract. Keep Studio editorial generation separate until a producer response satisfying Studio's existing `editorial_artifact` contract is available. Do not couple E11 to P1/P6.

## 9. Verdict

`C3_ISOLATED_ORCHESTRATION_PARTIAL` — A1 and the controlled fallback path execute, P1/P6 advisory and provenance survive in JarJar trace, and the Studio/E11 consumers remain separate. Partial status is required because JarJar returns its structural answer instead of the HTTP `final_answer` for A2, Studio correctly refuses the chat response as unproven editorial content, and historical fixtures remain unavailable. No producer correction was justified without changing an existing response contract.
