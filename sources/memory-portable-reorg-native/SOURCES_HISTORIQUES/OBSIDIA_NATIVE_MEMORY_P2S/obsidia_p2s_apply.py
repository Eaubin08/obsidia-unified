"""Guarded additive P2-S runtime patch on top of P2-P."""
from __future__ import annotations

import argparse
import ast
from pathlib import Path
import shutil


SIGN = "    precomputed_temporal_ars_ard: dict[str, Any] | None = None,\n"
ANCHOR = "    # P2-P: distinct temporal ARD / symbolic ARS candidate context only.\n"
REF = "                *p2p_ars_ard_refs,\n"
BLOCK = '''    # P2-S: caller-verified swarm observations; no consensus, learning or ACT.
    p2s_swarm_refs: list[str] = []
    if precomputed_swarm_graph is not None:
        from apps.obsidia_api.obsidia_swarm_context_bridge_p2s import (
            validate_and_project_swarm,
        )
        p2s_items, p2s_swarm_refs = validate_and_project_swarm(
            precomputed_swarm_graph,
        )
        context_items.extend(p2s_items)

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
    bridge = repo / "apps/obsidia_api/obsidia_swarm_context_bridge_p2s.py"
    candidate = bundle / bridge.name
    if not target.is_file() or not candidate.is_file() or bridge.exists():
        raise SystemExit("P2S_HOLD_SOURCE_OR_TARGET")
    raw = target.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    source = raw.decode("utf-8-sig").replace("\r\n", "\n")
    if ("# P2-P:" not in source
            or any(source.count(anchor) != 1 for anchor in (SIGN, ANCHOR, REF))):
        raise SystemExit("P2S_HOLD_RUNTIME_ANCHOR_MISMATCH")
    updated = source.replace(
        SIGN, SIGN + "    precomputed_swarm_graph: dict[str, Any] | None = None,\n"
    ).replace(ANCHOR, BLOCK + ANCHOR).replace(
        REF, REF + "                *p2s_swarm_refs,\n"
    )
    ast.parse(updated)
    ast.parse(candidate.read_text(encoding="utf-8-sig"))
    if not args.apply:
        print("P2S_PRECHECK=PASS")
        print("REPOSITORY_MODIFICATION=NONE")
        return
    backup = target.with_name(target.name + ".p2s_backup")
    if backup.exists():
        raise SystemExit("P2S_HOLD_BACKUP_ALREADY_EXISTS")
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
    print("P2S_RUNTIME_PATCH_APPLIED=PASS")
    print("P2S_RECOVERABLE_BACKUP=" + str(backup))
    print("FREEZE=HOLD")
    print("KX108_AUTHORITY=UNCHANGED")


if __name__ == "__main__":
    main()
