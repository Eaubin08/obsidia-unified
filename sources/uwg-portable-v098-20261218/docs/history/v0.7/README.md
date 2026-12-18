# Universal World Graph

## Runtime V0.7

Universal World Graph is a local, provenance-first world-knowledge runtime with
one canonical Python entry point, one orchestrator, versioned contracts and one
persistent SQLite graph. It represents the world, concepts, methods, sources and
research paths through the same graph and runtime.

```powershell
python -m worldgraph status
python -m worldgraph ask "What is known about gravity?" --mode understand
```

External acquisition is read-only and requires explicitly allowlisted HTTPS hosts
or local file roots. HTTP serving is optional and disabled by default. Local text
models and the vision adapter are opt-in. The V0.5 vision model is not installed;
real image recognition remains blocked and is not claimed.

V0.7 adds semantic alignment candidates, deterministic physical-quantity
normalization, passage-linked assertions, and non-destructive revision
proposals. A bounded live run compares NIST/BIPM light-speed statements and
NASA/USGS Earth-radius definitions. The reports distinguish real consultations
from synthetic contradiction/revision cases and preserve the observed limits.

## Status

- Package version: `0.7.0`.
- `FREEZE=HOLD`, `RELEASE=HOLD`, `KX108_AUTHORITY=UNCHANGED`.
- No Obsidia runtime dependency, no paid cloud model, no automatic GitHub push.
- See `IMPLEMENTATION_REPORT.md`, `CAPABILITY_MATRIX.md`,
  `FINAL_TEST_RESULTS.md`, `ARCHITECTURE_CONFORMANCE.md`,
  `DEPENDENCY_LOCK_REPORT.md`, `CUMULATIVE_UNDERSTANDING_REPORT.md`,
  `MULTISOURCE_CONFRONTATION_REPORT.md`, `CROSS_DOMAIN_TRANSFER_REPORT.md`,
  `SEMANTIC_ALIGNMENT_REPORT.md`, and `REVISION_HISTORY_REPORT.md`.

## Project doctrine

The design documents remain available in `docs/`: vision, doctrine, architecture,
contracts, native-memory provenance, universal graph, capability families and
roadmap. Native Obsidia memory recovery/integration is deliberately outside this
V0.5 pass. This repository does not certify a native-memory component merely by
reimplementing a similar feature.

## Confidentiality

This repository is public. Do not commit credentials, secrets, private Obsidia
code, protected archives or private source data. No push or external-repository
modification was performed in this pass.
