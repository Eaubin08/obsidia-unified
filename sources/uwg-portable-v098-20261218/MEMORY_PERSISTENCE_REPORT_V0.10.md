# Memory Persistence Report V0.10

All native-memory record kinds persist in existing SQLite `nodes`; references use existing typed `edges`; revisions use existing `revisions`; events use `events`. No schema migration was necessary and V0.9 data tables were preserved. Runtime-close/reopen tests retrieved typed memory and revision history. Temporary-versus-durable intent can be logged as `MemoryRetentionDecision`; existing soft-forget remains separate and history-preserving.

No content purge is performed by a retention record. This is intentional: it records a decision/intent and does not silently delete evidence or dependencies. Status: **TESTED_PASS** for shared-graph persistence and restart; automated dependency-safe retention/forget policy: **PARTIAL**.
