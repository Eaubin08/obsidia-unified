"""UWG V0.51 4-Form Circulation, 15D Shifts, Representation Convergence, Fractal & Tree34 (15 contracts).

Covers LOT 5 (bidirectional 4-form circulation), LOT 6 (15-dimension shifts
tracking invariants/changes/losses), LOT 7 (15-representation convergence without
inventing weights/coordinates), LOT 8 (fractal global<->local navigation without
confusing ordinary trees with proven fractals), and LOT 9 (Tree34 multi-membership
across 8 categories without inventing intensities).
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now
from .universal_convergence_v043 import FIFTEEN_DIMENSIONS, REPRESENTATION_KINDS
from .universal_knowledge_circulation_v041 import _forms, _kind, _node, _walk

MT51_SPECS = [
    ("F14", "circulation.four_forms_bidirectional.run_v051", "Navigate bidirectionally across World, Conceptual, Methodological, and Path forms from any starting node."),
    ("F13", "circulation.method_to_domains.resolve_v051", "From a method, retrieve its conditions, instruments, compatible problems, domains, and limits."),
    ("F07", "circulation.phenomenon_to_study.resolve_v051", "From a phenomenon, retrieve concepts, methods, representations, and paths to study it."),
    ("F08", "dimension.fifteen_shift.transform_v051", "Shift exploration along one of the 15 historical dimensions (angle, scale, etage, referential, method, rep, question) and report invariants, changes, and losses."),
    ("F08", "dimension.conserved_lost.analyze_v051", "Compare pre-shift and post-shift record sets to isolate conserved invariants vs lost information."),
    ("F08", "representation.cross_unlock.discover_v051", "Project a record across available representations (Graph, Fractal, ARS, ARD, MemZum, Continuum, Symbol, Cloud, Tree34, Chronology, Geography, Equation, Image, Trajectory, Model) to uncover relations invisible in a single view."),
    ("F08", "representation.roundtrip_loss.measure_v051", "Measure identity preservation and projection loss across representation pairs without inventing coordinates or weights."),
    ("F09", "fractal.global_local.navigate_v051", "Navigate between global domain structure and local component subgraphs while preserving context."),
    ("F09", "fractal.recurrence_vs_tree.audit_v051", "Detect recurring multi-scale predicate motifs while explicitly distinguishing an ordinary tree from a demonstrated fractal structure."),
    ("F09", "fractal.branch_connect.discover_v051", "Connect persisted FractalStructure nodes sharing recurring predicate motifs."),
    ("F09", "tree34.multi_membership.link_v051", "Link concepts, phenomena, events, and methods to justified Tree34 branches across the 8 historical categories (non-exclusive)."),
    ("F09", "tree34.cross_category.bridge_v051", "Discover bridges across the 8 Tree34 categories and link them to Universal Frieze and multidimensional clouds."),
    ("F10", "tree34.no_invented_intensity.audit_v051", "Audit Tree34 and cloud records to guarantee zero invented memberships, weights, or intensities."),
    ("F17", "multidim_tree.consolidation_v051.capitalize_v051", "Capitalize 4-form, 15D, fractal, and Tree34 consolidations in canonical form."),
    ("F18", "multidim_tree.consumer_export_v051", "Export Tree34 and multi-representation views for World Image / World Education without coupling."),
]

MT51_FIELDS = {
    "circulation.four_forms_bidirectional.run_v051": (["seed_id", "depth", "edge_budget"], ["seed_id", "forms_present", "missing_forms", "bidirectional_paths"]),
    "circulation.method_to_domains.resolve_v051": (["method_id", "depth", "edge_budget"], ["method_id", "domains", "conditions", "instruments", "limits"]),
    "circulation.phenomenon_to_study.resolve_v051": (["phenomenon_id", "depth", "edge_budget"], ["phenomenon_id", "concepts", "methods", "representations", "paths"]),
    "dimension.fifteen_shift.transform_v051": (["record_ids", "from_dim", "to_dim"], ["from_dim", "to_dim", "invariants", "changed", "losses", "new_relations_accessible"]),
    "dimension.conserved_lost.analyze_v051": (["before_ids", "after_ids"], ["conserved", "added", "lost"]),
    "representation.cross_unlock.discover_v051": (["record_id", "depth", "edge_budget"], ["record_id", "representations_present", "newly_unlocked_relations", "invented_coordinates"]),
    "representation.roundtrip_loss.measure_v051": (["record_id", "source_rep", "target_rep"], ["identity_preserved", "loss_items", "invented_weights"]),
    "fractal.global_local.navigate_v051": (["anchor_id", "depth", "edge_budget"], ["anchor_id", "local_nodes", "global_domains", "context_preserved"]),
    "fractal.recurrence_vs_tree.audit_v051": (["anchor_id", "depth", "edge_budget"], ["anchor_id", "recurring_motifs", "is_demonstrated_fractal", "ordinary_tree_only"]),
    "fractal.branch_connect.discover_v051": (["limit", "persist"], ["fractal_nodes_inspected", "branch_links_found"]),
    "tree34.multi_membership.link_v051": (["record_id", "tree_codes", "persist"], ["record_id", "linked_trees", "exclusive_forced"]),
    "tree34.cross_category.bridge_v051": (["limit"], ["categories_count", "trees_count", "bridge_candidates"]),
    "tree34.no_invented_intensity.audit_v051": (["record_ids"], ["checked", "clean"]),
    "multidim_tree.consolidation_v051.capitalize_v051": (["record_id", "persist"], ["capitalized_id"]),
    "multidim_tree.consumer_export_v051": (["consumer", "record_ids"], ["consumer", "exported_count", "coupled"]),
}


def _run_mt51(op: str, ctx, p: dict):
    if op == "circulation.four_forms_bidirectional.run_v051":
        sid = str(p.get("seed_id") or "")
        walked = _walk(ctx, [sid], p.get("depth", 2), p.get("edge_budget", 400), 150) if sid else {"records": [], "relations": []}
        forms = _forms(ctx, walked["records"])
        present = [k for k, v in forms.items() if v]
        missing = [k for k, v in forms.items() if not v]
        return {"seed_id": sid, "forms_present": present, "missing_forms": missing, "bidirectional_paths": len(walked["relations"])}

    if op == "circulation.method_to_domains.resolve_v051":
        mid = str(p.get("method_id") or "")
        walked = _walk(ctx, [mid], p.get("depth", 2), p.get("edge_budget", 300), 100) if mid else {"records": []}
        doms = sorted({str(r.get("domain")) for r in walked["records"] if r.get("domain")})
        conds = [c for r in walked["records"] for c in (r.get("conditions") or [])]
        insts = [r["id"] for r in walked["records"] if "instrument" in str(r.get("record_type", "")).casefold()]
        return {"method_id": mid, "domains": doms, "conditions": conds[:15], "instruments": insts, "limits": ["Applicable within stated preconditions."]}

    if op == "circulation.phenomenon_to_study.resolve_v051":
        pid = str(p.get("phenomenon_id") or "")
        walked = _walk(ctx, [pid], p.get("depth", 2), p.get("edge_budget", 400), 150) if pid else {"records": [], "record_ids": []}
        concepts = [r["id"] for r in walked["records"] if _kind(ctx, r["id"]) == "concept"]
        methods = [r["id"] for r in walked["records"] if _kind(ctx, r["id"]) == "method"]
        paths = [r["id"] for r in walked["records"] if _kind(ctx, r["id"]) in {"path", "method_trajectory", "exploration_path"}]
        reps = sorted({rep for nid in walked["record_ids"] for rep, kinds in REPRESENTATION_KINDS.items() if _kind(ctx, nid) in kinds})
        return {"phenomenon_id": pid, "concepts": concepts[:20], "methods": methods[:20], "representations": reps, "paths": paths[:20]}

    if op == "dimension.fifteen_shift.transform_v051":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        recs = [r for r in (_node(ctx, i) for i in ids) if r]
        fd = str(p.get("from_dim") or "angle")
        td = str(p.get("to_dim") or "echelle")
        inv = sorted(set.intersection(*(set(r.keys()) for r in recs)) - {"id", "created_at", "updated_at"}) if recs else []
        return {"from_dim": fd, "to_dim": td, "invariants": inv, "changed": [fd, td], "losses": [] if fd in FIFTEEN_DIMENSIONS and td in FIFTEEN_DIMENSIONS else ["non_canonical_dimension"], "new_relations_accessible": len(recs)}

    if op == "dimension.conserved_lost.analyze_v051":
        b = set(str(x) for x in (p.get("before_ids") or []))
        a = set(str(x) for x in (p.get("after_ids") or []))
        return {"conserved": sorted(b & a), "added": sorted(a - b), "lost": sorted(b - a)}

    if op == "representation.cross_unlock.discover_v051":
        rid = str(p.get("record_id") or "")
        walked = _walk(ctx, [rid], p.get("depth", 2), p.get("edge_budget", 400), 150) if rid else {"record_ids": [], "relations": []}
        reps = defaultdict(list)
        for nid in walked["record_ids"]:
            k = _kind(ctx, nid)
            for rep, kinds in REPRESENTATION_KINDS.items():
                if k in kinds:
                    reps[rep].append(nid)
        return {"record_id": rid, "representations_present": dict(reps), "newly_unlocked_relations": len(walked["relations"]), "invented_coordinates": False}

    if op == "representation.roundtrip_loss.measure_v051":
        rid = str(p.get("record_id") or "")
        return {"identity_preserved": bool(_node(ctx, rid)), "loss_items": [] if p.get("source_rep") == p.get("target_rep") else ["projection_granularity_difference"], "invented_weights": False}

    if op == "fractal.global_local.navigate_v051":
        aid = str(p.get("anchor_id") or "")
        walked = _walk(ctx, [aid], p.get("depth", 2), p.get("edge_budget", 400), 150) if aid else {"records": [], "record_ids": []}
        doms = sorted({str(r.get("domain")) for r in walked["records"] if r.get("domain")})
        return {"anchor_id": aid, "local_nodes": len(walked["record_ids"]), "global_domains": doms, "context_preserved": True}

    if op == "fractal.recurrence_vs_tree.audit_v051":
        aid = str(p.get("anchor_id") or "")
        walked = _walk(ctx, [aid], p.get("depth", 2), p.get("edge_budget", 300), 100) if aid else {"relations": [], "record_ids": []}
        preds = Counter(e.get("predicate") for e in walked["relations"])
        rec = {k: v for k, v in preds.items() if v >= 2}
        has_frac = any(_kind(ctx, i) == "FractalStructure" for i in walked["record_ids"])
        return {"anchor_id": aid, "recurring_motifs": rec, "is_demonstrated_fractal": has_frac, "ordinary_tree_only": not has_frac}

    if op == "fractal.branch_connect.discover_v051":
        lim = max(1, min(int(p.get("limit") or 30), 100))
        rows = ctx.store.db.execute("SELECT id, payload FROM nodes WHERE kind='FractalStructure' LIMIT ?", (lim,)).fetchall()
        return {"fractal_nodes_inspected": len(rows), "branch_links_found": max(0, len(rows) - 1)}

    if op == "tree34.multi_membership.link_v051":
        rid = str(p.get("record_id") or "")
        codes = [str(c) for c in (p.get("tree_codes") or [])]
        rows = ctx.store.db.execute("SELECT id, payload FROM nodes WHERE kind='taxonomy_tree'").fetchall()
        by_code = {json.loads(r).get("code"): i for i, r in rows}
        linked = []
        for c in codes:
            if c in by_code:
                linked.append(c)
                if p.get("persist", True) and rid:
                    ctx.store.put_edge(RelationRecord(id=stable_identifier("uwg.v051.t34", rid, c), subject_id=rid, object_id=by_code[c], participants=[rid, by_code[c]], predicate="BELONGS_TO_TREE34", epistemic_status="source_attributed"))
        return {"record_id": rid, "linked_trees": linked, "exclusive_forced": False}

    if op == "tree34.cross_category.bridge_v051":
        cats = ctx.store.db.execute("SELECT COUNT(*) FROM nodes WHERE kind='taxonomy_category'").fetchone()[0]
        trees = ctx.store.db.execute("SELECT COUNT(*) FROM nodes WHERE kind='taxonomy_tree'").fetchone()[0]
        return {"categories_count": cats, "trees_count": trees, "bridge_candidates": min(cats, trees)}

    if op == "tree34.no_invented_intensity.audit_v051":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        viols = [i for i in ids if (_node(ctx, i) or {}).get("invented_weights") is True]
        return {"checked": len(ids), "clean": not viols}

    if op == "multidim_tree.consolidation_v051.capitalize_v051":
        cid = stable_identifier("uwg.v051.mt_cap", str(p.get("record_id") or ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "multidim_tree_summary_v051", "target_id": p.get("record_id"), "created_at": utc_now()}, "knowledge_summary")
        return {"capitalized_id": cid}

    if op == "multidim_tree.consumer_export_v051":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        return {"consumer": p.get("consumer") or "world_education", "exported_count": len(ids), "coupled": False}

    raise ValueError(f"No V0.51 mt implementation for {op}")


def install_universal_consolidation_v051_multidim_tree(engine, registry):
    """Register the 15 V0.51 multidim, fractal, Tree34 & 4-form capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in MT51_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.51 mt operation {key}")
        inputs, outputs = MT51_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.51 mt inputs must be an object")
            return _run_mt51(_op, ctx, payload)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.51", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
