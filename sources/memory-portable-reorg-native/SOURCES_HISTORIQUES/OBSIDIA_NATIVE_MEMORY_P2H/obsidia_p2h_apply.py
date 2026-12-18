"""Guarded P2-H application to exact Windows native-memory worktree.

Run from outside repo. Refuses dirty target, unknown source shape or existing bridge.
Uses a recoverable backup, and does not stage, commit, push or affect KX108.
"""
from __future__ import annotations

import argparse
import ast
from pathlib import Path
import shutil
import subprocess
import sys


SIGNATURE = "    precomputed_memory_chain: dict[str, Any] | None = None,\n"
BUILD = "    try:\n        v2 = build_context_packet_v2(\n"
SOURCE_REFS = "                *source_refs_from_routing,\n"
INJECTION = '''    # P2-H: precomputed authorized graph evidence, read-only and advisory.
    p2h_native_graph_refs: list[str] = []
    if precomputed_native_graph_context is not None:
        from apps.obsidia_api.brody_native_graph_context_bridge import (
            validate_precomputed_native_graph_context,
        )
        p2h_items, p2h_native_graph_refs = (
            validate_precomputed_native_graph_context(precomputed_native_graph_context)
        )
        context_items.extend(p2h_items)

'''


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--candidate", required=True)
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    repo = Path(args.repo).resolve()
    source = repo / "apps/obsidia_api/brody_real_cognitive_join.py"
    bridge = repo / "apps/obsidia_api/brody_native_graph_context_bridge.py"
    candidate = Path(args.candidate).resolve()
    if not source.is_file() or not candidate.is_file():
        raise SystemExit("P2H_HOLD_REQUIRED_SOURCE_MISSING")
    if bridge.exists():
        raise SystemExit("P2H_HOLD_BRIDGE_ALREADY_EXISTS")
    status = subprocess.run(
        ["git", "-C", str(repo), "status", "--porcelain", "--",
         "apps/obsidia_api/brody_real_cognitive_join.py",
         "apps/obsidia_api/brody_native_graph_context_bridge.py"],
        capture_output=True, text=True, check=True,
    )
    if status.stdout.strip():
        raise SystemExit("P2H_HOLD_DIRTY_TARGET:" + status.stdout.strip())
    raw = source.read_bytes()
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    value = raw.decode("utf-8-sig").replace("\r\n", "\n")
    if any(value.count(anchor) != 1 for anchor in (SIGNATURE, BUILD, SOURCE_REFS)):
        raise SystemExit("P2H_HOLD_ANCHOR_MISMATCH")
    updated = value.replace(
        SIGNATURE, SIGNATURE + "    precomputed_native_graph_context: dict[str, Any] | None = None,\n"
    ).replace(BUILD, INJECTION + BUILD).replace(
        SOURCE_REFS, SOURCE_REFS + "                *p2h_native_graph_refs,\n"
    )
    ast.parse(updated)
    ast.parse(candidate.read_text(encoding="utf-8-sig"))
    if not args.apply:
        print("P2H_PATCH_CANDIDATE=READY")
        print("P2H_REPOSITORY_MODIFICATION=NONE")
        return 0
    backup = source.with_name(source.name + ".p2h_backup")
    if backup.exists():
        raise SystemExit("P2H_HOLD_BACKUP_ALREADY_EXISTS")
    shutil.copy2(source, backup)
    try:
        sep = "\r\n" if b"\r\n" in raw else "\n"
        encoded = updated.replace("\n", sep).encode("utf-8")
        source.write_bytes((b"\xef\xbb\xbf" if has_bom else b"") + encoded)
        shutil.copy2(candidate, bridge)
    except BaseException:
        shutil.copy2(backup, source)
        if bridge.exists():
            bridge.unlink()
        raise
    print("P2H_PATCH_APPLIED=PASS")
    print("P2H_RECOVERABLE_BACKUP=" + str(backup))
    print("FREEZE=HOLD")
    print("KX108_AUTHORITY=UNCHANGED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
