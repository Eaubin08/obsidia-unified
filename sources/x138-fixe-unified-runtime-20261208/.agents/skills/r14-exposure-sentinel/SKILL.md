---
name: r14-exposure-sentinel
description: Use this skill when verifying public error sanitization, R14 public boundaries, Brody cognitive receipts, or preventing sensitive credential/path leaks in public API responses. Triggers include "R14", "public error", "exposure", "sanitizer", "cognitive_runtime_receipt", "historical error", "4th segment", "exposure_success_raw_diagnostic", "exposure_corrupt_token_diagnostic", or any check ensuring internal diagnostics do not leak into public responses.
obsidia_mapping_type: reduced
obsidia_agents:
  - CANON_GUARDIAN
  - PROOF_SENTINEL
obsidia_reduction: public cognitive boundary sanitization and 3-segment error enforcement only
---

# R14 Exposure Sentinel

## Purpose

Enforce strict public error boundary sanitization under the owner-approved R14 contract (`ISOLATE_AND_RECORD_DEGRADATION`).
Ensure internal diagnostics retain full debug information under internal access controls, while public outputs expose ONLY authorized, sanitized 3-segment error codes (`STAGE:DEGRADED:SAFE_TYPE`) or authorized E11 degradation codes (`E11_SHADOW_INVALID_SNAPSHOT`), strictly blocking any 4th segment, file paths, credentials, or raw exception strings from leaking into public responses.

## When to use

- User asks about "R14", "public errors", "receipt sanitization", or "error exposure boundary".
- Reviewing or patching `apps/obsidia_api/routes/brody.py`, `apps/obsidia_api/brody_real_cognitive_join.py`, or `tests/integration_cognition/test_brody_to_e11_shadow_join.py`.
- Diagnosing mutants like `exposure_success_raw_diagnostic`, `exposure_corrupt_token_diagnostic`, or `exposure_unknown_stage`.
- Checking whether public receipts expose raw paths (`/virtual/...`), whitespace, colons beyond 2 segments, or synthetic tokens.

## When NOT to use

- Pure E11 shadow memory computation or B6 context assembly without error boundary aspects — use `proof-sentinel` or standard inspection.
- Kernel Lean/TLA+ formal verification — use `proof-sentinel`.
- Sigma policy evaluation without public cognitive receipt handling — use `sigma-surgeon`.

## Operating rules

1. **Internal vs Public Diagnostic Separation**:
   - Internal diagnostics (`_cog_receipt`): retain `{STAGE}:DEGRADED:{EXC_TYPE}:{MSG}` for all 17 recognized stages under internal controls.
   - Public diagnostics (`_exposed_receipt`): strictly sanitized to `{STAGE}:DEGRADED:{SAFE_TYPE}` with exactly 3 segments (`len(err.split(':')) == 3` and `err.count(':') <= 2`).
2. **Authorized E11 Degradation Codes**:
   - `ALLOWED_E11_ERROR_CODES = frozenset({"E11_SHADOW_INVALID_SNAPSHOT"})`.
   - Positive attribution required: only isolated failures originating in `_validate_snapshot` trigger E11 degradation (`COGNITION_SHADOW_MEMORY == "DEGRADED"`).
3. **Strict 17 Historical Stages Whitelist**:
   - 10 non-wave stages: `SEMANTIC_QUERY`, `INTENT`, `MICRO_CORE`, `REVERSE_OS`, `TREE_34D_INPUT`, `SIGMA`, `TREE_CANONICAL`, `READONLY_PC_CONTEXT`, `CONTEXT_PACKET_V2`, `DATA_PURITY_AGENT`.
   - 7 wave stages: `W1_RUNTIME_JOIN`, `W2_X108_ADMISSION`, `W3_BRODY`, `W4_MEMORY_RETRIEVAL`, `W4B_LOCAL_MODEL_EVIDENCE`, `W5_TREE_BRIDGE`, `W6B_SIGMA_BRIDGE`.
   - Any unknown stage must be rejected or retained strictly internally.
4. **Zero 4th Segment Leakage**:
   - Reject any token, secret, credential, path, or payload passed as a 4th segment after `{STAGE}:DEGRADED:{SAFE_TYPE}`.
   - Whitespace, slashes, backslashes, colons (>2), semicolons, newlines, and tabs are strictly forbidden in public error tokens.
5. **No False Degradation**:
   - A historical cognitive stage failure must NEVER cause false E11 degradation.
   - Successful E11 outputs must retain valid B6 context packets (`components.COGNITION_SHADOW_MEMORY != "DEGRADED"`) even if historical stages report diagnostics.
6. **No Silent Swallowing of Governance/Invariant Failures**:
   - Certified B6 invariants (`ContextBoundError`, `DuplicateStateError`, non-finite float `ValueError`) and uncertain-origin errors MUST propagate, never be converted to advisory degradation.

## Required Output Format

```
R14 Public Boundary:       <VERIFIED | LEAK_DETECTED | UNTESTED>
Historical Stages Checked: <list of stages or count / 17>
E11 Attribution Status:    <POSITIVE_ATTRIBUTED | GOVERNANCE_PROPAGATED | UNCERTAIN_PROPAGATED>
4th Segment Protection:    <ENFORCED (len == 3) | LEAK_RISK>
Public Error Tokens:       <list of sanitized tokens observed>
Sensitive Markers Leaked:  <NONE | list of detected leak markers>
Risk Level:                <NONE | LOW | MEDIUM | HIGH>
Recommended Action:        <one-line action or "NO_ACTION_REQUIRED">
```
