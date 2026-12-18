"""Guarded P2-M runtime wiring over already-applied P2-H join."""
from __future__ import annotations

import argparse
import ast
from pathlib import Path
import shutil
import sys


INTRO = "    signal_id = _signal_id(message, session_id)\n"
REPLACE = {
    "        balance_signal=precomputed_balance_signal,\n": "        balance_signal=p2m_balance_signal,\n",
    "        point_cloud_21d=precomputed_point_cloud_21d,\n": "        point_cloud_21d=p2m_point_cloud_21d,\n",
    "        memzum_activation=precomputed_memzum_activation,\n": "        memzum_activation=p2m_memzum_activation,\n",
}
BLOCK = '''    # P2-M: explicitly compose authorized graph evidence with optional deep signals.
    p2m_balance_signal = precomputed_balance_signal
    p2m_point_cloud_21d = precomputed_point_cloud_21d
    p2m_memzum_activation = precomputed_memzum_activation
    if (precomputed_native_graph_context is not None
            and all(isinstance(item, dict) for item in (
                precomputed_balance_signal,
                precomputed_point_cloud_21d,
                precomputed_memzum_activation,
            ))):
        from apps.obsidia_api.brody_native_graph_context_bridge import (
            validate_precomputed_native_graph_context,
        )
        from apps.obsidia_api.obsidia_relational_activation_p2k import (
            propose_relational_memory_activation,
        )
        from apps.obsidia_api.obsidia_relational_selector_bridge_p2l import (
            route_relational_hint_to_cognitive_signals,
        )
        validate_precomputed_native_graph_context(precomputed_native_graph_context)
        p2m_proposal = propose_relational_memory_activation(
            precomputed_native_graph_context,
        )
        p2m_routed = route_relational_hint_to_cognitive_signals(
            p2m_proposal,
            balance=precomputed_balance_signal,
            point_cloud=precomputed_point_cloud_21d,
            memzum=precomputed_memzum_activation,
        )
        p2m_balance_signal = p2m_routed["signals"]["balance"]
        p2m_point_cloud_21d = p2m_routed["signals"]["point_cloud"]
        p2m_memzum_activation = p2m_routed["signals"]["memzum"]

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
    package = repo / "apps/obsidia_api"
    files = ["obsidia_relational_activation_p2k.py",
             "obsidia_relational_selector_bridge_p2l.py"]
    if not target.is_file():
        raise SystemExit("P2M_HOLD_JOIN_MISSING")
    for name in files:
        if not (bundle / name).is_file() or (package / name).exists():
            raise SystemExit("P2M_HOLD_MODULE_MISSING_OR_ALREADY_PRESENT:" + name)
    old = target.read_bytes()
    bom = old.startswith(b"\xef\xbb\xbf")
    source = old.decode("utf-8-sig").replace("\r\n", "\n")
    if ("precomputed_native_graph_context: dict[str, Any] | None = None" not in source
            or source.count(INTRO) != 1
            or any(source.count(key) != 1 for key in REPLACE)
            or "# P2-M:" in source):
        raise SystemExit("P2M_HOLD_JOIN_CONTRACT_MISMATCH")
    updated = source.replace(INTRO, BLOCK + INTRO)
    for before, after in REPLACE.items():
        updated = updated.replace(before, after)
    ast.parse(updated)
    for name in files:
        ast.parse((bundle / name).read_text(encoding="utf-8-sig"))
    if not args.apply:
        print("P2M_PRECHECK=PASS")
        print("REPOSITORY_MODIFICATION=NONE")
        return
    backup = target.with_name(target.name + ".p2m_backup")
    if backup.exists():
        raise SystemExit("P2M_HOLD_BACKUP_EXISTS")
    shutil.copy2(target, backup)
    created = []
    try:
        eol = "\r\n" if b"\r\n" in old else "\n"
        target.write_bytes((b"\xef\xbb\xbf" if bom else b"")
                           + updated.replace("\n", eol).encode("utf-8"))
        for name in files:
            dest = package / name
            shutil.copy2(bundle / name, dest)
            created.append(dest)
    except BaseException:
        shutil.copy2(backup, target)
        for path in created:
            path.unlink()
        raise
    print("P2M_RUNTIME_PATCH_APPLIED=PASS")
    print("P2M_RECOVERABLE_BACKUP=" + str(backup))
    print("FREEZE=HOLD")
    print("KX108_AUTHORITY=UNCHANGED")


if __name__ == "__main__":
    sys.exit(main())
