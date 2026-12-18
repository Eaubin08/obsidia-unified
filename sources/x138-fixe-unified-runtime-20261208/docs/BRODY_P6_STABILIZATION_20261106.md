# Brody — P6-S stabilization, regression and preservation

Date: 2026-11-06

Scope: P6-A/B/C/E/F/G.
Verdict: **P6_PIPELINE_STABILIZED / PARTIAL**.

## Initial state and preservation

- Starting branch: `codex/brody-p6-evidence-20261105`.
- Starting HEAD: `17b85f8c1a386542f2b0f9e79d4b6c027c23819a`.
- Starting worktree contained local P6-E/F/G sources, reports, tests and evidence, plus three modified corpus WIP manifests. These changes were kept; no reset, clean, stash, manifest edit or corpus edit was performed.
- Pre-stabilization checkpoint: `docs/evidence/p6_stabilization_20261106/pre_stabilization_checkpoint.json`, SHA-256 `6d448b376b2dd1144c8b3338f61252fe5e411c27ad64a7774e7282a76f4f2ed0` (full inventory and digests are in the file).
- Post-validation checkpoint: `docs/evidence/p6_stabilization_20261106/post_validation_checkpoint.json`, SHA-256 `29ef86fc8bd877fa2c95d0f62dcd41010aca4a2b0e517c8983c9630ee6b5d782`.
- The three WIP manifest digests remained `DOWNLOAD_MANIFEST.json` `ccb7fc894d5fbb35fbd96ccfab73202081530cd74b610a35e112458e96cfd6cd`, `MANIFEST.json` `acf8d833e20e74f10476a47836e6517e26d3cc5db25ab57a0f7e49e229988bc1`, and `PRE_REASONING_CORPUS_PIN_V1.json` `6469f8f7dc042e18370234f1408b74db71232d967558bf566acab07b36d2dc76`.
- Protected SQLite corpus SHA-256 before and after: `a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd`.
- The earlier inaccessible path `docs/evidence/p6_f_local_20261105/combined/temp` remained inaccessible. No permission workaround was attempted. Preservation assertions cover only the named P6-F files recorded by the validator, not the inaccessible directory.

## Interface audit

The source path remains deliberately layered:

```text
Pinned FreeDict TEI → P6-E sourced entries → P6-F conditional decoding
                    → P6-G syllable/final candidates
P6-E explicit word bindings → P6-A verse evidence projection
```

The P6-F decoder checks source identity and preserves raw notation, variants, unresolved symbols and provenance. P6-G revalidates the P6-F payload and carries source and variant references into candidate analyses. Its final-symbol and terminal-sequence comparisons never certify a French poetic rhyme. The P6-A/expressive projection accepts supplied P6-A annotations and explicit P6-E word bindings; it does not accept P6-F/G output. The P6-E bindings are caller-declared and are not aligned automatically against text spans.

The missing G-to-projection bridge is an intentional, documented limit, not a regression. Adding it would require a new text/lemma/line alignment contract and would exceed this stabilization-only scope. No linguistic algorithm or projection behavior was changed.

## Functional scenarios and evidence

The targeted suite exercises the pinned TEI extraction of `lion`, its conditional P6-F decode and P6-G nucleus/final candidates; it also exercises `lion`/`liquide` final comparison, where output remains a candidate and rhyme stays unresolved. Separate real-source P6-E tests bind `lion` explicitly to a line and verify that the expressive projection retains the pronunciation as `SOURCE_ATTESTED_NOTATION_UNVALIDATED`. Unknown lemma, absent pronunciation, malformed/unsupported notation, variant, and unresolved prosody cases remain non-committal. The manual binding is not represented as automatic text-to-pronunciation matching.

The P6-G report records 23 focused G tests and its previous 195-test run. In this mission, the focused P6-E/F/G plus expressive-structure run passed **89 tests**. The consolidated P5/P6 run then passed **195 tests**. The sets overlap; these counts must not be summed. The consolidated run is the current result, not a restatement of the historical baseline.

The independent risk review approved the decision to retain the G/projection boundary and approved the P6-S evidence-target change. Consolidated integrity evidence reports the five protected corpus/pin/manifest inputs unchanged and the three named P6-F artifacts unchanged.

## Stabilization change

Only `tools/validate_brody_p6_c_offline.py` changed for this mission. It now accepts `--p6-s`, rejects combining that selector with `--p6-f`, `--p6-g` or `--targeted`, and writes the existing full P5/P6 selection to the fresh `docs/evidence/p6_stabilization_20261106/consolidated` directory. This avoids overwriting the prior P6-G `combined` proof. No P0-P5 implementation, lexical corpus or linguistic behavior was changed.

## Test results and integrity

| Check | Result |
|---|---:|
| Targeted P6-E/F/G and expressive tests | 89 passed |
| Consolidated P5/P6 (`python tools/validate_brody_p6_c_offline.py --p6-s`) | 195 passed / 0 failed |
| Corpus, pin and manifest integrity | unchanged |
| Named P6-F evidence integrity | unchanged |
| `git diff --check` | pass |
| Independent boundary/evidence review | APPROVE |

The raw JUnit report contains a machine hostname. Its separate public derivative is `docs/evidence/p6_stabilization_20261106/published/results.xml`; only the `hostname` attribute is replaced with `REDACTED`. `publication_manifest.json` records source and derivative hashes and the transformation. Other consolidated artifacts containing absolute user-profile paths or corpus-derived snapshots are retained locally and excluded from publication. The FreeDict TEI and `lexicon.db` are also excluded.

## Limits and status

- P6-E: source and extraction verified; the raw TEI is not included in the publication bundle.
- P6-F: conditional IPA decoding from project documentation; the historical edition’s per-entry notation is not independently declared.
- P6-G1: partial; nucleus and boundary candidates are available, but unresolved clusters/glides and French metric rules remain.
- P6-G2: partial; phonetic terminal comparisons and candidate partitions are available, but no French poetic rhyme is certified.
- E/F/G are not automatically aligned into the expressive projection. Manual bindings remain explicitly caller-supplied.
- P6 overall remains `PARTIAL`; 195 passing tests do not close the linguistic coverage contract.
- P7 remains `NOT_STARTED`.

## Publication record

The dedicated stabilization branch is `codex/brody-p6-stabilization-20261106`. The stabilization commit is `e78bd42d150c433d24869865b09bc78c18e22cae` with message `fix(brody): stabilize P6 phonetic and expressive pipeline`; it contains the 25-file inventory shown by that commit. The authorized publication is limited to this branch.

Excluded from the commit: the three corpus WIP manifests, `lexicon.db`, the raw FreeDict TEI, P6-C/E/F/G historical local evidence directories, the consolidated files with absolute user-profile paths, corpus-derived stored-record snapshots, and all other unstaged WIP. The public JUnit derivative and its transformation manifest are included. The remote branch URL is `https://github.com/Eaubin08/obsidia-x108-proofs/tree/codex/brody-p6-stabilization-20261106`; remote SHA verification is reported in the mission completion record.

## Final verdict

`P6_PIPELINE_STABILIZED / PARTIAL`

`P0–P5 PRESERVED`

`P6_E/F/G INTEGRATION PARTIAL`

`TESTS PASS`

`GITHUB_PUBLICATION_AUTHORIZED / remote confirmation pending`

`P6 OVERALL PARTIAL`

`P7_NOT_STARTED`
