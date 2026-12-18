# C5 Brody / Studio — Route Prequalification Parity Report

Date: 2026-11-12  
Verdict: `C5_STUDIO_CLOSED` for the pinned service-client brief, V1 and V2 only.

## Scope and preservation

This pass compared the pinned historical Brody producer with the existing Studio consumer on the exact service-client brief. It did not modify producer code, Studio code, pins, manifests, corpora, or WIP. No commit, merge, push, deployment, or service startup occurred.

The USB package remained read-only. Python ran with `PYTHONDONTWRITEBYTECODE=1` and `-B`; SQLite disk connections were constrained to read-only/immutable access. The write guard observed no USB write or mutation attempts. Socket connection attempts were blocked; no HTTP request or live service was used.

## Exact input and provenance

Brief:

> Rédige une publication LinkedIn expliquant Comment une petite entreprise peut utiliser l'IA pour améliorer son service client sans perdre le contact humain ?

UTF-8 SHA-256: `0d5b58a30f9fcda116eae9073c95a314ef4b3c95d38379fdb54bd5d57cb0f0d0`.

Producer root: `G:\OBSIDIA_STUDIO_RECOVERY_20261027\passe10e2\producer_cbad0125\source`  
Studio deployment root: `G:\OBSIDIA_STUDIO_RECOVERY_20261027\passe10e2`  
Producer route and pipeline modules were imported from that pinned source. Studio's actual `studio_native_editorial.py` consumer was imported from the isolated Studio worktree. Admission receipts reported base checkpoint `cbad01257c027e5861a1c0610d418dfd02fc8342`, overlay `72809eb3528e74f6a027cda50aebdb2c4b83974e`, and manifest SHA-256 `e017a794b73c57688841ab4b2bc168d3765f0585e9d5ebb853602a9d442d4ddc`.

Historical reports document live HTTP success for this brief. This pass did not establish which exact import path the historical PID had loaded, and it does not claim a new HTTP end-to-end execution.

## First divergence and diagnosis

The apparent V1/V2 prequalification failures were not reproducible with the exact Unicode input. An earlier PowerShell-to-Python diagnostic had corrupted accented characters in its piped source (`Rédige` and `améliorer`); its refusal outputs are excluded from the results. With the UTF-8 string represented using Unicode escapes, the route recognized the editorial request and reached the native producer for both versions.

The first `INVALID_JSON` from E11 was also a test-boundary artifact: the direct Python route function returned a Python dictionary, which was passed to the JSON-only consumer without the HTTP serialization step. Applying FastAPI's `jsonable_encoder`, then a strict JSON serialize/parse round-trip in memory, reproduced the actual response boundary. E11 then returned `CONTEXT_LIMITED`, and Studio admitted both artifacts. No route or validator correction was demonstrated or applied.

The symbols `redige` and `linkedin` remained unresolved in the pre-reasoning evidence. They were preserved as uncertainties; this brief's candidate had no essential unresolved dependency and was not assigned an invented meaning.

## Positive route and Studio results

| Version | Request selection | Route result | Draft SHA-256 | E11 | Studio |
|---|---|---|---|---|---|
| V1 | Version omitted; V1 default | `CONSULTATIVE_DRAFT_AVAILABLE` / `BRODY_NATIVE_EDITORIAL_V1`; candidate `DRAFT_AVAILABLE` | `e947e40d4a0dce01002d46d941c7ce5b92ef263aaabc1d88638b465fcae4d04d` | `CONTEXT_LIMITED` | `PASS`, lineage verified |
| V2 | `editorial_version=V2` explicit | `CONSULTATIVE_DRAFT_AVAILABLE` / `BRODY_NATIVE_EDITORIAL_V2`; candidate `DRAFT_AVAILABLE` | `b60160dc5373caa57a9161c8174edaf0d1c84981088dc962d18ed63b9b71da68` | `CONTEXT_LIMITED` | `PASS`, lineage verified |

Both Studio receipts retained `KX108_ONLY`, `model_calls=0`, human approval required, and publication forbidden. `CONTEXT_LIMITED` was preserved, not promoted to full context. Observed E11 limit reasons included unresolved B6/E11 context and degraded receipt surfaces.

## Negative and default-selection checks

| Case | Observed result | Assessment |
|---|---|---|
| Exact editorial brief without a version field | V1 `DRAFT_AVAILABLE`; no V2 selection | PASS: V1 remains default; V2 is not inferred |
| Genuine Brody capabilities question | `BRODY_CAPABILITIES_INTENT` / `BRODY_CAPABILITIES` | PASS: B6 capability response remains available |
| Non-editorial request with explicit V2 | `HOLD` / `EDITORIAL_INTENT_REQUIRED` | PASS: V2 eligibility guard remains active |
| Synthetic brief with essential unknown `zorbax` | `HOLD`; `ESSENTIAL_UNRESOLVED_DEPENDENCY` | PASS: essential unknown is not resolved by invention |
| In-memory mutation of an admitted V1 artifact's `final_answer` | Studio refused with `BRODY_NATIVE_ARTIFACT_INVALID` | PASS: artifact integrity refusal retained |

The `zorbax` case is a synthetic negative fixture, not historical evidence. The valid V1/V2 bodies came from the real route and producer. The in-memory mutation did not alter any file or historical artifact.

## Execution counts and limits

Observed targeted outcomes: **2 positive route-to-Studio admissions, 4 qualification/default checks, and 1 tampered-artifact refusal; 7 expected outcomes, 0 unexpected results.** These were bounded Python executions, not a `pytest` suite. The earlier guard result `24 PASS / 1 SKIP` remains historical and was not rerun. No broad suite was run.

The route function was called directly with provider/model/memory/apply flags disabled. The FastAPI JSON boundary was exercised in memory. This was not a real HTTP request. Automation was replaced at its side-effect boundary with an empty read-only result; the native producer, route, artifact exposure, and Studio validator were real. Socket attempts were blocked and did not reach a service. Therefore this report does not claim live-service parity or general editorial admissibility beyond this brief.

## Changes and Git state

No code, tests, configuration, pin, or manifest were changed. This report is the only file created by this pass. Existing WIP in the Brody, Studio, and Monde worktrees was preserved; no changes were made to those worktrees.

## Verdicts

- `BRODY_V1_ROUTE_PASS` — exact brief reaches the pinned native V1 producer and is admitted by the real Studio validator.
- `BRODY_V2_ROUTE_PASS` — explicit V2 reaches the pinned native V2 producer and is admitted by the real Studio validator.
- `C5_STUDIO_CLOSED` — bounded to this pinned service-client brief and these two versions. This is not a generalization claim.
- No route prequalification repair was needed. The observed early failures came from malformed test input or bypassing the JSON transport boundary.
- No new pin is needed for this unchanged pinned producer. Any future producer-code modification requires a separately verified new pin before Studio admission.

## Verification and rollback

Non-destructive report verification:

```powershell
Get-Content -Raw docs/BRODY_C5_ROUTE_PREQUALIFICATION_REPAIR_V1.md
git diff --check -- docs/BRODY_C5_ROUTE_PREQUALIFICATION_REPAIR_V1.md
git status --short -- docs/BRODY_C5_ROUTE_PREQUALIFICATION_REPAIR_V1.md
```

If this report is found inaccurate, rollback is limited to removing this newly created file; no pre-existing report, code, WIP, pin, or evidence is to be altered.
