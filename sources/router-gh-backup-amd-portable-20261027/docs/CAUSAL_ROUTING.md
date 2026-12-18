# Causal Routing — Track 1 AMD Doctrine

## Principle

Pattern matching *proposes* a local route.  
Causal intervention *certifies* it.

A local solver that fires on a superficial pattern is not a closed route — it
is a hypothesis. A causally certified local closure is one that passes six
types of adversarial stress test: noise, substitution, ablation, neighbor
rejection, collision, and order independence.

**Scope:** Certification is limited to the declared scenarios in
`benchmarks/data/causal_cases.json`. It does not prove general causal
correctness beyond the fingerprints explicitly tested.

---

## Escalation path

```
local failure
  -> Qwen local
  -> provider-agnostic validation
  -> one bounded local repair if needed
  -> revalidation
  -> verified answer or UNRESOLVED
```

Fireworks is not the fallback target. No causal certification work is
executed during official grading.

---

## The Six Intervention Types

### 1. Noise invariance

Irrelevant decorations (polite prefixes, case changes, extra whitespace,
synonym noun labels) must not change the answer. A solver whose output
shifts under noise is sensitive to presentation artifacts that carry no
causal weight.

### 2. Decisive substitution

Changing the variable that *decides* the answer must change the answer.
Substitution confirms that the solver is causally responsive to the
deciding quantity, not to a coincidental surface feature.

### 3. Required evidence ablation

Removing a piece of evidence that is *necessary* for the answer must cause
abstention — not a fallback answer, not a guess. A solver that answers
without its required evidence is producing a false closure.

### 4. Neighboring unsupported cases

Prompts that are semantically adjacent to the contract but explicitly
outside it must cause abstention. This prevents scope creep where a
solver generalises past its verified boundary.

### 5. Cross-solver collision detection

When two families share surface features, exactly one solver must win
and the other must correctly abstain. Collision testing verifies cascade
priority is semantically correct, **not** that the raw collision rate is
zero. Two metrics are reported separately:

- `raw_cross_solver_collision_rate` — descriptive: fraction of collision
  scenarios where ≥2 adapters fired (may legitimately be >0)
- `cross_solver_collision_rejection_rate` — target 100%: of those raw
  collisions, how many were correctly handled by the cascade

These two metrics must never be conflated.

### 6. Order independence

The correct family solver must fire regardless of cascade position. Order
independence is tested via **offline adapter simulation** (not by permuting
the live cascade, which is unsafe):

- All testable solver functions are called individually on each prompt
- Multiple deterministic orderings are tried: normal, reversed, 2 rotations
- A case is order-independent when the first-match winner is identical
  across all orderings (or all orderings abstain)
- A case is order-dependent when the winner changes → reported as
  `order_dependence`

If a solver cannot be called safely in isolation, it is documented as
untestable (`order_untestable_cases`) rather than silently counted as
independent.

---

## Answer-relation descriptors (schema 1.1)

| Descriptor | Meaning |
|---|---|
| `closes` | Any solver fires |
| `abstains` | No solver fires |
| `numeric:V` | Solver fires and last numeric in answer equals V |
| `label:V` | Answer starts with label V (case-insensitive) |
| `contains:V` | Answer contains literal string V |
| `same_as_base` | Answer equals base answer (whitespace-normalised) |
| `answer_changes` | Answer differs from base answer |

**Canonical key:** `answer_relation` (not `expected_answer_relation`).  
**Missing key:** loader raises a configuration error (no fallback).  
**Unknown relation:** `evaluate_relation` returns `(False, failure_reason)`.

### Fail-closed semantics

`same_as_base` and `answer_changes` require a **resolved** `base_answer`:
- If the base case abstained, `base_answer = None`
- Both relations return `(False, reason)` when `base_answer is None`
- A noise or substitution case **never passes** simply because its base
  is missing or abstained

---

## Group certification model

A **causal group** = all scenarios sharing the same `group_id`.

A group is **fully certified** when:
1. It has a `base` scenario
2. The base case fires locally (`base_closed = True`)
3. It has all five required intervention types present:
   `base`, `noise`, `substitution`, `ablation`, `neighbor`
4. All five pass

`collision` and `order` scenarios are **control groups**, not causal groups.
They are measured separately and do not count towards
`causally_certified_local_closures`.

`causally_certified_local_closures` = count of fully certified causal groups
whose base case fires locally. Each certified group represents one
fingerprint where the solver can be trusted to avoid a remote call.

---

## Token estimation

`tokens_avoided_by_causally_certified_closures` is an **estimate**, never an
observed measurement. The formula is:

```
C × T
```

where:
- C = `causally_certified_local_closures` (certified groups with base closed)
- T = `LIVE_TOKENS_PER_REMOTE_CALL` from
  `benchmarks/hidden_like_benchmark.py` (canonical source)
- The field `measurement_type = "estimated_not_observed"` is always set

If the canonical constant cannot be imported, the field reports
`"available": false` with an explicit reason.

---

## Target metrics

| Metric | Target |
|---|---|
| `causal_false_local_closures` | **0** |
| `order_dependence` | **0** |
| `required_evidence_ablation_success` | **100%** |
| `neighbor_rejection_rate` | **100%** |
| `irrelevant_noise_invariance` | 100% |
| `decisive_substitution_sensitivity` | 100% |
| `cross_solver_collision_rejection_rate` | 100% |
| `raw_cross_solver_collision_rate` | descriptive — not a target |
| `observed_incompatible_collisions` | ideally 0 |

---

## Anti-tautology guarantee

The harness includes a `TestAntiTautology` class that proves the harness
is not trivially wired to return True. Each test asserts that
`evaluate_relation` returns `(False, non-None)` for a specific error
class:

1. Substitution with unchanged answer → detected
2. Noise with changed answer → detected
3. Answer present after ablation → detected
4. Answer present after neighbor → detected
5. `same_as_base` without base → fail-closed
6. `answer_changes` without base → fail-closed
7. Two incompatible solvers firing → collision detected
8. Two adapters with different answers → order dependence detected
9. Unknown relation → explicit failure
10. False closure in aggregate → detected

---

## File map

| File | Purpose |
|---|---|
| `app/semantic/causal_scenario.py` | Types, `evaluate_relation` (fail-closed), adapter simulation utilities |
| `benchmarks/data/causal_cases.json` | 66 scenario definitions (schema 1.1) |
| `benchmarks/causal_intervention_matrix.py` | Runner, group certification, simulation, reports |
| `tests/test_causal_local_closures.py` | 85-test harness + anti-tautology class |
| `reports/causal_local_closure.json` | Machine-readable results (generated) |
| `reports/CAUSAL_LOCAL_CLOSURE_REPORT.md` | Human-readable report (generated) |
