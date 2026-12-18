"""Guarded additive P2-V patch on top of P2-S."""
from __future__ import annotations

import argparse
import ast
from pathlib import Path
import shutil


SIGN = "    precomputed_swarm_graph: dict[str, Any] | None = None,\n"
ANCHOR = "    # P2-S: caller-verified swarm observations; no consensus, learning or ACT.\n"
REF = "                *p2s_swarm_refs,\n"
BLOCK = '''    # P2-V: trace-preserving consolidation proposals (not forgetting writes).
    p2v_consolidation_refs: list[str] = []
    if precomputed_graph_consolidation is not None:
        from apps.obsidia_api.obsidia_consolidation_context_bridge_p2v import (
            validate_and_project_consolidation,
        )
        p2v_items, p2v_consolidation_refs = validate_and_project_consolidation(
            precomputed_graph_consolidation,
        )
        context_items.extend(p2v_items)

'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--bundle", required=True)
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    repo = Path(args.repo).resolve()
    bundle = Path(args.bundle).resolve()
    target = repo / "apps/obsidia_api/brody_real_cognitive_join.py"
    bridge = repo / "apps/obsidia_api/obsidia_consolidation_context_bridge_p2v.py"
    candidate = bundle / bridge.name
    if not target.is_file() or not candidate.is_file() or bridge.exists():
        raise SystemExit("P2V_HOLD_SOURCE_OR_TARGET")
    raw = target.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    source = raw.decode("utf-8-sig").replace("\r\n", "\n")
    if ("# P2-S:" not in source
            or any(source.count(anchor) != 1 for anchor in (SIGN, ANCHOR, REF))):
        raise SystemExit("P2V_HOLD_RUNTIME_ANCHOR_MISMATCH")
    updated = source.replace(
        SIGN, SIGN + "    precomputed_graph_consolidation: dict[str, Any] | None = None,\n"
    ).replace(ANCHOR, BLOCK + ANCHOR).replace(
        REF, REF + "                *p2v_consolidation_refs,\n"
    )
    ast.parse(updated)
    ast.parse(candidate.read_text(encoding="utf-8-sig"))
    if not args.apply:
        print("P2V_PRECHECK=PASS")
        print("REPOSITORY_MODIFICATION=NONE")
        return
    backup = target.with_name(target.name + ".p2v_backup")
    if backup.exists():
        raise SystemExit("P2V_HOLD_BACKUP_ALREADY_EXISTS")
    shutil.copy2(target, backup)
    try:
        ending = "\r\n" if b"\r\n" in raw else "\n"
        target.write_bytes((b"\xef\xbb\xbf" if bom else b"")
                           + updated.replace("\n", ending).encode("utf-8"))
        shutil.copy2(candidate, bridge)
    except BaseException:
        shutil.copy2(backup, target)
        if bridge.exists():
            bridge.unlink()
        raise
    print("P2V_RUNTIME_PATCH_APPLIED=PASS")
    print("P2V_RECOVERABLE_BACKUP=" + str(backup))
    print("FREEZE=HOLD")
    print("KX108_AUTHORITY=UNCHANGED")


if __name__ == "__main__":
    main()
