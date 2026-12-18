# Native Memory Activation V0.11

Status: IMPLEMENTED; synthetic activation/integration scenarios TESTED_PASS. Package/runtime 0.11.0. Freeze and release remain HOLD.

`memory.activate` is routed through `WorldGraphRequest(mode="activate_memory")`, the existing `world.query` handler, central registry, and shared SQLite `GraphStore`. The activation scans persisted typed memory records, uses lexical candidates only as seeds, follows graph relations under configured limits, attaches context, provenance, revisions and epistemic status, and optionally persists an activation record plus Ouroboros trace. It never acquires sources implicitly.

Integration: `worldgraph/memory_activation.py`, `native_memory_contracts.py`, `native_memory.py`, `capabilities.py`, `public_api.py`, `cli.py`, `http_api.py`, `runtime.py`. Twelve synthetic scenarios A-L plus canonical Python/CLI and acquisition-refusal tests exercise this build. See `FINAL_TEST_RESULTS_V0.11.md`.

Boundary: retrieval is graph/lexical deterministic candidate retrieval, not general semantic understanding. It cannot infer missing knowledge, broad meaning, or domain truth. HTTP is optional and existing loopback-only. No external source was fetched in this pass.
