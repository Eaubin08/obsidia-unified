# LIVE Frontier Report — 20260712_131358_live

27 real paid Fireworks calls (9 per profile, identical task set/order/routes).
Direct-comparison arm kept in estimate mode (TRACK1_LIVE_SKIP_DIRECT).
Models called: ['accounts/fireworks/models/deepseek-v4-pro', 'accounts/fireworks/models/glm-5p1', 'accounts/fireworks/models/gpt-oss-120b']

| Profile | Meaning | Calls | Total tokens | Mean | Historical |
|---|---|---:|---:|---:|---:|
| A | original budgets, no compact, no stripping | 9 | 4261 | 473 | 4265 |
| B | compact budgets/system, no stripping | 9 | 2550 | 283 | 2650 |
| C | compact + P5D stripping (current runtime) | 9 | 2467 | 274 | 2438 |

**Historical 4265 -> 2650 -> 2438 status: REPRODUCED within run variance**
(A -4, B -100 improved, C +29 regressed slightly — all within remote generation variance).

Routes changed across profiles: 0. False local closures: 0. All answers English.

## Quality gate — FAIL

- 6-7 of 9 calls per profile carry finish_reason=length / truncated flags,
  INCLUDING baseline profile A with the original large budgets.
- One answer (nb_cache_no_complexity, B and C) returned no final content.
- Several code/plan answers open with meta-reasoning ("Analyze the Request:")
  despite the compact system prompt.
- Diagnosis: gpt-oss-120b reasoning-token consumption; a model-behavior
  issue on open-ended frontier tasks, present before P5D and unchanged by it.
- Per the release rule, token improvement does not count as success when a
  live answer fails quality. The JUDGED Docker path is unaffected
  (8/8 local, 0 tokens, no remote call).

Official hidden AMD evaluation: unknown.
