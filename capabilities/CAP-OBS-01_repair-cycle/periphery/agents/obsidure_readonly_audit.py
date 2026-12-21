"""Bounded, static, read-only Python audit for Obsidure."""

from __future__ import annotations

import ast
import hashlib
import os
import stat
from pathlib import Path
from typing import Any


MAX_FILES = 200
MAX_BYTES = 512_000
EXCLUDED = {
    ".git", ".venv", "venv", "__pycache__",
    ".pytest_cache", "node_modules",
}



def _check_path_components(path: Path, root: Path) -> None:
    """Refuse les composants reparse/symlink visibles du p?rim?tre."""
    try:
        relative = path.relative_to(root)
    except ValueError as exc:
        raise ValueError("OUT_OF_SCOPE_FILE") from exc

    for candidate in (root, *(
        root.joinpath(*relative.parts[:i])
        for i in range(1, len(relative.parts) + 1)
    )):
        info = candidate.lstat()
        attrs = getattr(info, "st_file_attributes", 0)
        reparse = bool(
            attrs & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
        )
        if stat.S_ISLNK(info.st_mode) or reparse:
            raise ValueError("REPARSE_POINT_BLOCKED")


def _read_bounded_regular_file(
    path: Path, root: Path, limit: int
) -> bytes:
    """Lecture born?e sur FD ; protection Windows partielle, non atomique."""
    _check_path_components(path, root)

    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0)
    flags |= getattr(os, "O_NOINHERIT", 0)
    flags |= getattr(os, "O_NOFOLLOW", 0)

    fd = os.open(path, flags)
    try:
        before = os.fstat(fd)
        if not stat.S_ISREG(before.st_mode):
            raise ValueError("NON_REGULAR_FILE_BLOCKED")

        attrs = getattr(before, "st_file_attributes", 0)
        if attrs & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0):
            raise ValueError("REPARSE_POINT_BLOCKED")

        if before.st_size > limit:
            raise ValueError("FILE_SIZE_LIMIT")

        with os.fdopen(fd, "rb", closefd=False) as stream:
            data = stream.read(limit + 1)

        if len(data) > limit:
            raise ValueError("FILE_SIZE_LIMIT")

        after = os.fstat(fd)
        if (
            before.st_dev != after.st_dev
            or before.st_ino != after.st_ino
            or before.st_size != after.st_size
            or before.st_mtime_ns != after.st_mtime_ns
        ):
            raise ValueError("FILE_CHANGED_DURING_READ")

        _check_path_components(path, root)
        return data
    finally:
        os.close(fd)


def audit_python_workspace(root: str | Path) -> dict[str, Any]:
    """Inspect an explicitly supplied directory without executing code."""
    workspace = Path(root).absolute()

    report: dict[str, Any] = {
        "schema": "OBSIDURE_READONLY_AUDIT_V0",
        "root": str(workspace),
        "status": "BLOCKED",
        "finding_status": "NOT_EVALUATED",
        "files_inspected": 0,
        "files_skipped": 0,
        "excluded_directories": 0,
        "findings": [],
        "evidence": [],
        "limitations": [
            "STATIC_SYNTAX_ONLY",
            "NO_RUNTIME_OR_BEHAVIORAL_VERIFICATION",
        ],
        "decision_authority": "KX108_ONLY",
        "readonly": True,
        "emits_act": False,
        "memory_write": False,
        "kernel_mutation": False,
    }

    if not workspace.is_dir() or workspace.is_symlink():
        report["limitations"].append("INVALID_OR_SYMLINK_ROOT")
        return report

    workspace = workspace.resolve()
    candidates: list[Path] = []
    skipped = 0
    excluded_directories = 0

    walk_errors = []

    def on_walk_error(error: OSError) -> None:
        walk_errors.append(type(error).__name__)

    try:
        for directory, subdirs, filenames in __import__("os").walk(
            workspace, followlinks=False, onerror=on_walk_error
        ):
            current = Path(directory)
            allowed_dirs = []

            for dirname in sorted(subdirs):
                candidate_dir = current / dirname
                if dirname in EXCLUDED:
                    excluded_directories += 1
                    continue

                try:
                    info = candidate_dir.lstat()
                    attrs = getattr(info, "st_file_attributes", 0)
                    is_reparse = bool(
                        attrs & getattr(
                            stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0
                        )
                    )
                    if stat.S_ISLNK(info.st_mode) or is_reparse:
                        skipped += 1
                        report["limitations"].append(
                            "REPARSE_DIRECTORY_SKIPPED"
                        )
                        continue
                except OSError as exc:
                    skipped += 1
                    report["limitations"].append(
                        "DIRECTORY_STAT_ERROR:" + type(exc).__name__
                    )
                    continue

                allowed_dirs.append(dirname)

            subdirs[:] = allowed_dirs

            for filename in sorted(filenames):
                candidate = current / filename
                if candidate.suffix != ".py":
                    continue
                if candidate.is_symlink():
                    skipped += 1
                    report["limitations"].append("SYMLINK_FILE_SKIPPED")
                    continue
                candidates.append(candidate)

    except OSError as exc:
        report["limitations"].append(
            "DISCOVERY_ERROR:" + type(exc).__name__
        )
        return report

    candidates.sort(key=lambda p: str(p.relative_to(workspace)))
    if len(candidates) > MAX_FILES:
        skipped += len(candidates) - MAX_FILES
        report["limitations"].append("FILE_LIMIT_REACHED")
        candidates = candidates[:MAX_FILES]

    for path in candidates:
        relative = path.relative_to(workspace).as_posix()

        try:
            resolved = path.resolve(strict=True)
            if not resolved.is_relative_to(workspace):
                skipped += 1
                report["limitations"].append("OUT_OF_SCOPE_FILE")
                continue

            try:
                data = _read_bounded_regular_file(
                    path, workspace, MAX_BYTES
                )
            except ValueError as exc:
                skipped += 1
                report["limitations"].append(str(exc))
                continue

            digest = hashlib.sha256(data).hexdigest()
            report["evidence"].append({
                "path": relative,
                "sha256": digest,
                "bytes": len(data),
            })
            report["files_inspected"] += 1

            try:
                ast.parse(data, filename=relative)
            except (SyntaxError, UnicodeError) as exc:
                report["findings"].append({
                    "path": relative,
                    "kind": "PYTHON_PARSE_ERROR",
                    "line": getattr(exc, "lineno", None),
                    "detail": type(exc).__name__,
                })

        except (OSError, ValueError) as exc:
            skipped += 1
            report["limitations"].append(
                "READ_ERROR:" + type(exc).__name__
            )

    if walk_errors:
        report["limitations"].append("DISCOVERY_INCOMPLETE")
        report["limitations"].extend(
            "WALK_ERROR:" + name for name in sorted(set(walk_errors))
        )
        skipped += len(walk_errors)

    report["files_skipped"] = skipped
    report["excluded_directories"] = excluded_directories
    if not candidates and report["files_inspected"] == 0:
        report["limitations"].append("NO_PYTHON_FILES")
    report["limitations"] = list(dict.fromkeys(report["limitations"]))
    report["status"] = (
        "INCOMPLETE"
        if skipped or report["files_inspected"] == 0
        else "COMPLETE"
    )
    report["finding_status"] = (
        "NOT_EVALUATED"
        if report["files_inspected"] == 0
        else "FINDINGS_PRESENT"
        if report["findings"]
        else "CLEAN"
    )
    return report
