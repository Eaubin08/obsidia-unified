NATIVE_MEMORY_GLOBAL_REGRESSION_CONTRACT_MIGRATION_V1

Scope: tests only (3 existing test files). No runtime/module edits.

Verified from 2026-11-18 user's audit:
- Historical index: 3267 records
- Runtime index: 3418 records
- Additive distributed records: 151
- Missing base records: 0
- Duplicate IDs: 0
- KX108 boundary violations: 0

Candidate explicitly separates legacy index parity from additive runtime
retrieval. Excerpts are deliberately not required to match byte-for-byte:
native strips the intake wrapper and uses a longer excerpt budget.

Graphiti's historical guard is no longer an active route dependency. The
legacy test becomes a MEMZUM / optional readonly-Graphiti boundary check.

This is a TEST CONTRACT MIGRATION candidate, not production repair proof.
Before acceptance, run historical regression, M1/M2 and M3 V6 in an isolated
sandbox carrying the exact worktree state. Do not promote by test edits alone.

The bundled script only checks applicability; it does not apply or run tests.
REPOSITORY_MODIFICATION=NONE
DIRECT_APPLY=NONE
KX108_AUTHORITY=UNCHANGED
FREEZE=HOLD
