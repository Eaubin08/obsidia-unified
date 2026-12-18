# Bio-inspired coordination V0.12

**Status: TESTED_PASS as route preference signals; PARTIAL relative to biological coordination.**

Existing `CollectiveSignal` records remain in the shared graph. Route outcome signals now distinguish success/partial/failure/preference; a decaying half-life ranks source-profile preferences. Failures can lower route preference. Signals never alter epistemic status (`truth_effect=false`). The planner preserves multiple provider groups and route options; no autonomous agent colony or full bee-bidding model was implemented.
