# Dependency Lock Report — V0.7

- Project version: `0.7.0`.
- Runtime requirements remain pinned in `pyproject.toml` and `requirements.lock`.
- Resolved environment snapshot: `requirements-resolved.lock`.
- Development/test pins: `requirements-dev.lock`.
- No dependency was added specifically for V0.7; unit normalization uses the existing deterministic implementation.
- Virtual environment check: `python -m pip check` → `No broken requirements found.`
- No paid cloud service or mandatory external service introduced.

The lock files include pre-existing environment packages; see each lock file for exact versions. Model availability is not required for the V0.7 deterministic alignment and comparison path.
