# Path learning V0.12

**Status: TESTED_PASS for persisted preference feedback and decay; quality learning PARTIAL.**

Successful/partial/failed public path outcomes are persisted using the existing path store and source-profile collective signals. The selector adds bounded, exponentially decayed preference to domain overlap and provider capability. A prior path is not a reliability assertion. The current utility feedback uses retrieval/acquisition status, not independent truth verification; this limitation is explicit in the recorded path metadata.
