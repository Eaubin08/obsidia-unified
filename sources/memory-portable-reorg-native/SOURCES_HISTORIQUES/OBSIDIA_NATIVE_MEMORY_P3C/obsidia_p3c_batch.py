"""One-shot guarded P3-C preparation; no runtime activation or route edits."""
from __future__ import annotations

import argparse
import ast
from pathlib import Path
import shutil

RELATIVE = Path("apps/obsidia_api/obsidia_native_memory_runtime_gate_p3c.py")
REQUIRED = (
    "apps/obsidia_api/brody_real_cognitive_join.py",
    "apps/obsidia_api/routes/brody.py",
    "apps/obsidia_api/brody_native_memory_store.py",
    "apps/obsidia_api/brody_native_graph_context_bridge.py",
    "apps/obsidia_api/obsidia_ars_ard_context_bridge_p2p.py",
    "apps/obsidia_api/obsidia_swarm_context_bridge_p2s.py",
    "apps/obsidia_api/obsidia_consolidation_context_bridge_p2v.py",
)
JOIN_MARKERS = (
    "precomputed_native_graph_context", "precomputed_temporal_ars_ard",
    "precomputed_swarm_graph", "precomputed_graph_consolidation",
    "precomputed_balance_signal", "precomputed_point_cloud_21d",
    "precomputed_memzum_activation", "precomputed_memory_chain",
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True)
    parser.add_argument("--bundle", required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    repo, bundle = Path(args.repo).resolve(), Path(args.bundle).resolve()
    source = bundle / RELATIVE.name
    target = repo / RELATIVE
    if not (repo / ".git").exists():
        raise SystemExit("P3C_HOLD_NOT_WORKTREE")
    missing = [name for name in REQUIRED if not (repo / name).is_file()]
    if missing:
        raise SystemExit("P3C_HOLD_MISSING_DEPENDENCIES:" + ",".join(missing))
    if not source.is_file() or target.exists():
        raise SystemExit("P3C_HOLD_SOURCE_MISSING_OR_TARGET_EXISTS")
    candidate = source.read_text(encoding="utf-8-sig")
    ast.parse(candidate)
    join = (repo / REQUIRED[0]).read_text(encoding="utf-8-sig")
    ast.parse(join)
    for marker in JOIN_MARKERS:
        if marker not in join:
            raise SystemExit("P3C_HOLD_JOIN_MARKER_MISSING:" + marker)
    print("P3C_PRECHECK=PASS")
    print("P3C_DEPENDENCIES_VERIFIED=" + str(len(REQUIRED)))
    print("P3C_COGNITIVE_MARKERS_VERIFIED=" + str(len(JOIN_MARKERS)))
    if args.apply:
        try:
            shutil.copyfile(source, target)
        except BaseException:
            if target.exists():
                target.unlink()
            raise
        print("P3C_DORMANT_MODULE_INSTALLED=PASS")
    else:
        print("P3C_REPOSITORY_MODIFICATION=NONE")
    print("P3C_ROUTE_MODIFICATION=NONE")
    print("P3C_STORAGE_ALLOCATION=NONE")
    print("P3C_RUNTIME_ACTIVATION=DISABLED")
    print("FREEZE=HOLD")
    print("KX108_AUTHORITY=UNCHANGED")


if __name__ == "__main__":
    main()
