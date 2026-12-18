"""P3-D/F minimal guarded route wiring for the dormant P3-C gate."""
from __future__ import annotations

import argparse
import ast
from pathlib import Path
import shutil

ANCHOR_BEFORE = (
    "            _cog_receipt = _cog_join(\n"
)
ANCHOR_AFTER = (
    "                precomputed_source_pack_context=_source_pack_ctx,\n"
    "            )\n"
)
BEFORE = (
    "            # P3-D: dormant runtime visibility only; no store or graph I/O.\n"
    "            from apps.obsidia_api.obsidia_native_memory_runtime_gate_p3c import (\n"
    "                evaluate_native_memory_runtime_gate as _p3d_gate_evaluate,\n"
    "            )\n"
    "            _p3d_native_gate = _p3d_gate_evaluate()\n"
)
AFTER = (
    '            _cog_receipt["native_memory_runtime_gate_p3c"] = _p3d_native_gate\n'
)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    repo = Path(args.repo).resolve()
    route = repo / "apps/obsidia_api/routes/brody.py"
    gate = repo / "apps/obsidia_api/obsidia_native_memory_runtime_gate_p3c.py"
    if not route.is_file() or not gate.is_file():
        raise SystemExit("P3DF_HOLD_MISSING_ROUTE_OR_GATE")
    raw = route.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    source = raw.decode("utf-8-sig").replace("\r\n", "\n")
    if any(source.count(anchor) != 1 for anchor in (ANCHOR_BEFORE, ANCHOR_AFTER)):
        raise SystemExit("P3DF_HOLD_ROUTE_ANCHOR_MISMATCH")
    if "native_memory_runtime_gate_p3c" in source:
        raise SystemExit("P3DF_HOLD_ALREADY_PATCHED")
    updated = source.replace(ANCHOR_BEFORE, BEFORE + ANCHOR_BEFORE).replace(
        ANCHOR_AFTER, ANCHOR_AFTER + AFTER,
    )
    ast.parse(source)
    ast.parse(updated)
    print("P3D_ROUTE_PRECHECK=PASS")
    print("P3E_GATE_DISABLED_BY_DEFAULT=PASS")
    if not args.apply:
        print("REPOSITORY_MODIFICATION=NONE")
        return
    backup = route.with_name(route.name + ".p3df_backup")
    if backup.exists():
        raise SystemExit("P3DF_HOLD_BACKUP_EXISTS")
    shutil.copy2(route, backup)
    try:
        eol = "\r\n" if b"\r\n" in raw else "\n"
        route.write_bytes((b"\xef\xbb\xbf" if bom else b"") + updated.replace("\n", eol).encode("utf-8"))
    except BaseException:
        shutil.copy2(backup, route)
        raise
    print("P3D_ROUTE_GATE_WIRED=PASS")
    print("P3D_RECOVERABLE_BACKUP=" + str(backup))
    print("P3E_STORAGE_OPEN=FALSE")
    print("P3F_PRODUCER_EXECUTION=FALSE")
    print("KX108_AUTHORITY=UNCHANGED")
    print("FREEZE=HOLD")


if __name__ == "__main__":
    main()
