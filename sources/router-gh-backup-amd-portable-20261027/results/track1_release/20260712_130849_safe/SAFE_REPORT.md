# SAFE Track 1 Release Pack — 20260712_130849_safe

- git commit: d4265d87aa98b5b897554cc8f754284fdfbb83f4 (+ uncommitted accuracy-hardening lot, inventoried)
- grader: PRACTICE_INSTRUCTION_GRADER_V2
- All commands run with FIREWORKS_API_KEY/BASE_URL/ALLOWED_MODELS removed from the child env.

| Gate | Result |
|---|---|
| Full test suite | 1261 passed |
| AMD guide practice (schema/instruction/semantic/English) | 8/8 on all four layers |
| Legacy regression (all layers) | 8/8 |
| Generalisation holdout | instruction 21/24, semantic 6/24 — the other 18 escalate or abstain correctly (dry-run) |
| Adversarial false passes | 0 |
| Frontier dry | 15 local / 12 frontier-escalation / 8 governed |
| False local closures | 0 |
| Fireworks calls / tokens | 0 / 0 |
| Official runner + strict validator | PASS on both surfaces, 0 tokens, 0/8 remote |

Official hidden AMD evaluation: unknown.
