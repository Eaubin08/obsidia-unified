# Cumulative Understanding Report — V0.7

## Protocol and evidence class

`artifacts/v07_cumulative_alignment.json` is a synthetic, held-out local-file experiment. The seed representation (water boiling point 100 °C) was written to a SQLite graph, the runtime closed and reopened, then the same held-out target text (373.15 K) was analyzed. Baseline and enriched runs used the same target question/source and one acquisition each. The oracle is an explicit unit-conversion expectation, not a model-generated answer.

## Results

| Measure | BASELINE | ENRICHED |
|---|---:|---:|
| Correct agreement candidates | 0 | 1 |
| Proposed candidate alignments | 0 | 1 |
| Precision (this single case) | 0.0 (no proposal) | 1.0 |
| Recall (this single case) | 0.0 | 1.0 |
| False positives | 0 | 0 |
| New target acquisitions | 1 | 1 |
| Persisted prior assertions reused | 0 | 1 |
| Assertions available after restart | n/a | 2 |

The enriched graph improved the one targeted alignment outcome; it did not reduce acquisitions in this setup. One positive synthetic case cannot establish general accuracy, source independence, or broad cumulative understanding. No real-world factual claim is inferred from this fixture.
