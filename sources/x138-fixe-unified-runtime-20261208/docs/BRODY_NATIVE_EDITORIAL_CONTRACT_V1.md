# BRODY_NATIVE_EDITORIAL_V1 — offline capability contract

This connector is a new bounded editorial composition policy using existing
PredicateUnits, SENS/B6, pre-reasoning, corpus, Reverse OS, True Voice and native
realization. It is not a new language parser, knowledge base or model writer.
It is NOT connected to `/api/brody/chat` or Ingress yet.

## Representation

- `editorial_intent`: positive requested consultative draft, not reported/negated.
- `subject`: actor, predicate, object, goal and source PredicateUnit IDs.
- `audience`: contextual inference from subject; its basis remains explicit.
- `platform`: explicit LinkedIn token from the native grammar tokenizer.
- `constraints`: bounded budget constraint, time-saving goal, draft-only.
- `candidate_propositions`: native advisory operation relations; each carries
  ID, code origin/function/hash, relevance, scope, role, factual/epistemic status
  and evidence references.
- `selected_propositions`: purpose-relevant operations, explicitly scored.
- `editorial_plan`: introduction, development, example, conclusion, each with
  selected proposition IDs. Role/relevance ordering differs from candidate order.
- `uncertainties`: all original unresolved symbols. No false C273 closure.
- `evidence_refs`: empty without independent documentary qualification.
- `draft`: text, author BRODY, status CONSULTATIVE_DRAFT, empty factual claims,
  ordered proposition IDs and content digest; null on HOLD.
- `provenance`: brief digest, actual function paths/hashes, native composition
  origin, zero model calls. Reproducible lineage is not service authentication.

## New policy versus reused capacities

New: a finite inventory of advisory operations (bound an experiment, choose a
task, try a draft response, review, compare time), relevance selection and
rhetorical planning. These contain relation complements, not a completed post.
They are program-authored proposals, not verified knowledge or retrieved facts.

Reused: French tokenization/PredicateUnits and corpus POS; SENS/B6 observations;
canonical Router and rights classification; C265–C274 snapshots unchanged;
C275 response calibration; Reverse OS style projections; native realization
invoked through a dedicated True Voice realization port.

Domain is explicitly bounded to an IA/time-saving brief about a small business.
There is no general open-ended editorial reasoning or ideation claim.

## Boundaries

KX108_ONLY, readonly, advisory_only, emits_act=false, memory_write=false,
MEMORY_WRITE_HOLD. The connector never publishes or authorizes actions.
Router refusal, upstream HOLD/BLOCK/DENY/unknown authority, contradictory
context, unsupported/ambiguous/negative brief, absent plan, missing lexical
source, incomplete grammatical realization or C275 failure all prevent a draft.

External facts, including self-labelled VERIFIED documents and Qwen text, are
excluded. The existing True Voice contradiction detector can trigger HOLD;
it is bounded, not a general contradiction or truth oracle. B8 is unchanged;
no attestation or production writer is fabricated. Absence of documentary
evidence permits hypothetical proposals only, never factual promotion.

The original unresolved symbols and resolution_required remain intact. A draft
must not assert them as known. Consultative realization is separate from the
public pipeline's semantic sufficiency condition; no public HOLD is converted
to success. Local labels such as Ardennes remain unresolved and are not used
as established geographical assertions in the text.

## Artifact verification and Studio

`validate_native_editorial_artifact` recomputes lineage from the same brief and
checks selected relations, plan, realization, uncertainty, C275, code hashes,
authorship and governance. This is an offline reproducibility check, not a
cryptographic receipt, factual verifier or runtime identity certificate.

The current Studio consumer refuses unresolved symbols and does not recognize
this source contract. It remains unchanged. The historical A/B/C assertions
remain unchanged: C must still fail until actual Studio compatibility exists.
Do not omit the pre-reasoning snapshot or pretend to be an allowed runtime
source to obtain that PASS. The future consumer must preserve this complete
contract and make any consultative admission explicit.

## Verification

Offline fixtures only; no network, service restart, model call, publication,
canonical memory write, commit or push. Positive demonstration requires a
native plan, grammatical realization and reproducible provenance. Negative
cases cover ambiguity, unknown subject, contradictory context, absent usable
propositions, unverified facts, Qwen/copy imposture, missing plan, HOLD/BLOCK,
missing corpus and missing documentary source. Tests include artifact mutants.
