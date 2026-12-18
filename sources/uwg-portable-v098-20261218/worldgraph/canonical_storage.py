"""Canonical permanent storage resolution and anti-duplication guard for Universal World Graph."""
from __future__ import annotations

import os
import tempfile
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
CANONICAL_DIR = REPO_ROOT / "data" / "canonical"
CANONICAL_DB_PATH = CANONICAL_DIR / "worldgraph.sqlite3"
CANONICAL_MANIFEST_PATH = CANONICAL_DIR / "manifest.json"
CANONICAL_REVISIONS_DIR = CANONICAL_DIR / "revisions"
CANONICAL_BACKUPS_DIR = CANONICAL_DIR / "backups"
LEGACY_PRODUCTION_DB_PATH = REPO_ROOT / "data" / "worldgraph.sqlite3"


def resolve_canonical_db_path(ensure_dir: bool = True) -> Path:
    """Return the single permanent canonical SQLite database path."""
    if ensure_dir:
        CANONICAL_DIR.mkdir(parents=True, exist_ok=True)
        CANONICAL_REVISIONS_DIR.mkdir(parents=True, exist_ok=True)
        CANONICAL_BACKUPS_DIR.mkdir(parents=True, exist_ok=True)
    return CANONICAL_DB_PATH


def _is_test_db_path(target_path: Path | str) -> bool:
    if str(target_path) == ":memory:":
        return True
    p = Path(target_path).resolve()
    tmp_root = Path(tempfile.gettempdir()).resolve()
    try:
        p.relative_to(tmp_root)
        return True
    except ValueError:
        return False


def guard_no_versioned_full_copy(target_path: Path | str) -> None:
    """Raise ValueError if a caller attempts to create a per-version full SQLite copy in artifacts/."""
    if str(target_path) == ":memory:":
        return
    p = Path(target_path).resolve()
    parts_lower = [part.lower() for part in p.parts]
    name_lower = p.name.lower()
    if "artifacts" in parts_lower and ".sqlite3" in name_lower and (
        "candidate" in name_lower or "checkpoint" in name_lower or "uwg_v" in name_lower
    ):
        raise ValueError(
            f"Blocked per-version full SQLite copy in artifacts: {p}. "
            f"Use permanent canonical path: {CANONICAL_DB_PATH}"
        )


def guard_no_legacy_or_duplicate_production_db(
    target_path: Path | str,
    *,
    allow_backup: bool = False,
) -> None:
    """Block legacy data/worldgraph.sqlite3 and unauthorized full SQLite copies outside backups/tests."""
    if str(target_path) == ":memory:":
        return
    guard_no_versioned_full_copy(target_path)
    p = Path(target_path).resolve()
    if p == LEGACY_PRODUCTION_DB_PATH.resolve():
        raise ValueError(
            f"Blocked legacy production database path: {p}. "
            f"Use permanent canonical path: {CANONICAL_DB_PATH}"
        )
    if _is_test_db_path(p) or p == CANONICAL_DB_PATH.resolve():
        return
    if allow_backup:
        try:
            p.relative_to(CANONICAL_BACKUPS_DIR.resolve())
            return
        except ValueError:
            pass
    # Block unauthorized parallel production SQLite files inside REPO_ROOT/data or REPO_ROOT/artifacts
    for forbidden_root in (REPO_ROOT / "data", REPO_ROOT / "artifacts"):
        try:
            p.relative_to(forbidden_root.resolve())
            raise ValueError(
                f"Blocked parallel/duplicate SQLite path under {forbidden_root.name}/: {p}. "
                f"Use permanent canonical path: {CANONICAL_DB_PATH}"
            )
        except ValueError as exc:
            if "Blocked parallel/duplicate" in str(exc):
                raise


def resolve_runtime_db_path(database: str | Path | None = None, *, allow_implicit_in_test: bool = True) -> Path | str:
    """Resolve runtime database path, defaulting to CANONICAL_DB_PATH and blocking legacy/implicit-test DB."""
    if database is None:
        if not allow_implicit_in_test and os.getenv("PYTEST_CURRENT_TEST"):
            raise ValueError(
                "Tests must pass an explicit isolated database path (e.g. ':memory:' or tmp_path); "
                "implicit access to canonical production DB from pytest is forbidden."
            )
        return resolve_canonical_db_path()
    if str(database) == ":memory:":
        return ":memory:"
    p = Path(database).resolve()
    if p == LEGACY_PRODUCTION_DB_PATH.resolve():
        raise ValueError(
            f"Legacy production path is forbidden: {p}. "
            f"Use permanent canonical path: {CANONICAL_DB_PATH}"
        )
    guard_no_versioned_full_copy(p)
    return database


def resolve_cli_db_path() -> Path | str:
    """Resolve CLI/HTTP production DB to CANONICAL_DB_PATH, isolating pytest calls without explicit test DB."""
    env_db = os.getenv("WORLDGRAPH_DB")
    if os.getenv("PYTEST_CURRENT_TEST"):
        if env_db and _is_test_db_path(env_db):
            return resolve_runtime_db_path(env_db)
        return ":memory:"
    return resolve_canonical_db_path()
