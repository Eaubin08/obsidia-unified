# Exploration Persistence and Resume Report — V0.8

Typed exploration records persist in the existing SQLite `nodes` table; their semantic links use the existing `edges` table and event log. There is no exploration database or secondary memory. The restart scenario started an investigation with forward/reverse paths, appended a step, recorded a blocked stop reason, closed the engine, reopened the same database, resumed with an explicit orientation, and retrieved the step, paths, status and stop reason.

Human orientation uses the existing human-review store and registry. The selected decision is copied into exploration history; resume is rejected while a linked review remains pending. Dependency annotations record before/after step payloads in the event stream and persist an `ExplorationRevision`.

Trace reads are bounded to 1,000 records per typed collection; relation cycle scanning has a configurable bounded edge scan and reports truncation. Large graph completeness requires a subsequent paginated/streaming design.


## V0.9 open-path persistence

`exploration.open_paths` traverses existing stored edges and writes each branch to the existing `exploration_path` and `exploration_step` node kinds, attaching IDs to the existing ExplorationRecord. It has no conceptual path cap; callers bound execution through `operation_budget` (1-—10,000) and `max_depth` (1-—100). The V0.9 test opens two branches and retrieves both from the persisted trace. Existing V0.8 restart behavior remains covered by regression tests.
