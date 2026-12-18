# Dependency Lock Report — V0.8

## V0.13

- Package version: `0.13.0` in `pyproject.toml` and `worldgraph.__version__`.
- No new runtime dependency was added. Direct runtime pins remain `pypdf==7.2.0`, `Pillow==13.0.0`, and `certifi==2026.11.20`.
- `requirements-resolved.lock` records the resolved environment, including test tools and editable local project; no remote Git dependency was added.
- Final environment validation is recorded in `FINAL_TEST_RESULTS_V0.13.md`; no paid/cloud service or external runtime was introduced.
- The three public-source HTTP integrations use the existing standard-library transport.

- Project version: `0.8.0` in `pyproject.toml` and `worldgraph.__version__`.
- No new runtime or development dependency was needed for V0.8.
- Runtime pins remain `pypdf==7.2.0`, `Pillow==13.0.0`, and `certifi==2026.11.20` in `requirements.lock`.
- Test/tool pins remain in `requirements-dev.lock`.
- `requirements-resolved.lock` records the current resolved environment and local editable project as `-e .`; it does not point to a remote Git source.
- `pip check` reported no broken requirements in the V0.8 final campaign.
- No cloud service or service installation was introduced.


## V0.9

- Package version is `0.9.0` in `pyproject.toml` and `worldgraph.__version__`.
- No dependency was added or upgraded. Runtime pins and resolved lock remain unchanged from V0.8.
- V0.9 uses Python stdlib JSON/SQLite and the existing contract layer.
- Final virtual-environment `pip check`: TESTED_PASS, no broken requirements.
- Editable package metadata refresh (`pip install -e . --no-deps`) was performed for version 0.9.0; no package download or external service was needed.
- No Obsidia service, cloud model, or Git operation was used to publish the package.

## V0.10

- Package version: `0.10.0` in `pyproject.toml` and `worldgraph.__version__`.
- No dependency added or upgraded. Runtime pins remain `pypdf==7.2.0`, `Pillow==13.0.0`, `certifi==2026.11.20`; native memory uses Python standard library and existing SQLite.
- Editable install refreshed package metadata to 0.10.0; pip reported all three runtime requirements already satisfied.
- Final `pip check`: **TESTED_PASS**, no broken requirements. No cloud or external service was added.

## V0.11 dependency status

No dependency was added for cross-memory activation. It uses Python standard-library retrieval/comparison and existing SQLite storage. Package version is 0.11.0. Full environment install/check and regression results are recorded in `FINAL_TEST_RESULTS_V0.11.md` after the final campaign.

## V0.11 dependency resolution and check

Package target and installed editable metadata: `universal-world-graph==0.11.0`. Runtime dependency pins remain pypdf 7.2.0, Pillow 13.0.0, certifi 2026.11.20; the resolved lock also pins build/test tooling. No runtime dependency was added for V0.11. `pip check` reported no broken requirements after editable installation. Full result: TESTED_PASS. No paid or cloud dependency was added.

## V0.14 dependency status

Package target: `0.14.0`. No new package dependency was introduced; V0.14 uses the existing runtime dependencies and Python standard library. Final environment `pip check`: TESTED_PASS, no broken requirements. No paid or cloud service was added.
