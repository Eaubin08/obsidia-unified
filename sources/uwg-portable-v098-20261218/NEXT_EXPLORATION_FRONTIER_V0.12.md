# Next exploration frontier V0.12

1. Replace generic JSON flattening for enabled providers with versioned provider schemas and source-field-to-contract mappings (GBIF species records, Wikidata candidates, literature metadata, NASA event structures); preserve raw-response nonretention.
2. Use API-returned canonical result identifiers to fetch targeted record details where the public API permits; preserve query lineage and per-record reuse rights.
3. Add held-out answer references curated independently and domain-review scoring; report precision/recall, factual support, and abstention quality.
4. Add safe evaluation profiles for A?E using isolated SQLite copies and explicit capability toggles; do not mutate the primary graph.
5. Evaluate source selection by query family and observed evidence usefulness rather than result count; track freshness and failure reasons.
6. Improve typed knowledge-gap relations and route progress outcomes, including deduplication/repetition detection.
7. Expand real public-source coverage only after checking current terms, rate limits, output schema and a useful target question.
8. Keep FREEZE and RELEASE HOLD pending founder review.
