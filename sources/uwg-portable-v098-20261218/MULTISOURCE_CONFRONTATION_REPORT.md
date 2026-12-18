# Multisource Confrontation Report — V0.7

## Live read-only consultation

Run: `python scripts/v07_live_confrontation.py`, 2026-12-01. Four of four allowlisted HTTPS pages were retrieved; originals were not retained. The reproducible artifact stores URI, provider, fetch time, SHA-256, source group/role/policy, assertion and evidence IDs, normalized units and short excerpts.

| Pair | Source claims | Outcome | Independence |
|---|---|---|---|
| NIST CODATA / BIPM | Speed of light in vacuum = 299,792,458 m/s | `AGREEMENT_CANDIDATE`; both normalize to SI speed, with source evidence IDs | `independent_candidate` based on distinct declared groups; not proven independent |
| NASA NSSDC / USGS NSHMP | Earth equatorial radius = 6,378.137 km; authalic mean radius = 6,371.0072 km | `CONTEXT_DIFFERENCE`; both map to Earth/radius, but `radius_definition` differs | `independent_candidate`; not proof of independence |

On runtime close/reopen, the live scenario verified persistence and reran confrontation. There were 4 source records and 4 extracted measurement assertions. Neither pair is a contradiction. No genuine factual disagreement was manufactured or observed. Unit strings were normalized from the source markup while original unit strings and excerpt locators remain recorded. Provider publication date and named author were unavailable in these extracted source records. Item-level license terms were not independently reviewed; the access policy labels institutional public reference and explicitly leaves reuse terms unassessed.

## Synthetic fixture coverage

The V0.7 unit tests cover agreement after °C/K normalization, incompatible dimensions, tolerance, and a context difference. These fixtures are not real-source consultation and are not counted as real confrontation demonstrations. Insufficient-evidence behavior remains conservative when context or units are missing.

## Conclusion

Semantic identity candidates now permit different wording to reach factual comparison, with explicit context and unit checks. The live pass demonstrates one agreement candidate and one context difference, not a real contradiction and not proven source independence. Artifact: `artifacts/v07_live_confrontation.json`.
