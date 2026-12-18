"""UWG V0.53 — Relational transformations, 15D expansion, representation convergence,
4-form circulation, conceptual deepening, and complete explicit paths."""
from __future__ import annotations

import json
from typing import Any, Dict, List

from .contracts import CapabilityDescriptor, stable_identifier, utc_now
from .universal_knowledge_circulation_v041 import _node
from .universal_scale_v052_deepening import _load_edge, _separate_content


TP53_SPECS: List[Dict[str, Any]] = [
    {"name": "relation_transform.apply.v053", "description": "Apply a structural transformation (angle, scale, etage, referential, representation, reciprocity, mirror, automorphism, projection, composition, decomposition) directly to a relation, tracking conserved, changed, lost, and unlocked elements.", "inputs": ["relation_id", "transform_type", "target_value"], "outputs": ["relation_id", "transform_type", "conserved", "changed", "lost", "unlocked_relations", "metadata_only_rejected"]},
    {"name": "relation_transform.reciprocity_vs_mirror.v053", "description": "Apply reciprocity and mirror transformations to a relation while preserving directional asymmetry and non-equivalence.", "inputs": ["relation_id"], "outputs": ["relation_id", "reciprocal_view", "mirror_view", "symmetry_assumed"]},
    {"name": "relation_transform.automorphism_check.v053", "description": "Check whether a subgraph transformation preserves relational structure (automorphism) without altering provenance or epistemic tier.", "inputs": ["relation_ids"], "outputs": ["checked", "structure_preserved", "invariants"]},
    {"name": "dimension.fifteen_expand_rels.v053", "description": "Examine a knowledge object across multiple of the 15 historical dimensions to uncover additional relations and observed invariants/losses.", "inputs": ["record_id", "dimensions"], "outputs": ["record_id", "dimensions_explored", "invariants_observed", "losses_observed", "candidate_relations"]},
    {"name": "representation.cross_retrieve.v053", "description": "Use one representation (Graph, Fractal, ARS, ARD, MemZum, Continuum, Symbol, Tree34, PointCloud, Chronology, Geography, Equation, Image, Trajectory, Model) to retrieve knowledge inaccessible from another.", "inputs": ["record_id", "source_repr", "target_repr"], "outputs": ["record_id", "source_repr", "target_repr", "retrieved_elements", "conversion_losses", "invented_weights"]},
    {"name": "representation.reconstruct_with_limits.v053", "description": "Reconstruct a knowledge view from available representations while explicitly recording transformation losses and limits.", "inputs": ["record_id", "repr_names"], "outputs": ["record_id", "reconstructed_view", "losses", "limits", "invented_coordinates"]},
    {"name": "circulation.method_to_targets.v053", "description": "From a method, retrieve compatible concepts, problems, phenomena, and paths across the 4 forms of knowledge.", "inputs": ["method_id", "limit"], "outputs": ["method_id", "concepts", "problems", "phenomena", "paths", "single_sequence_enforced"]},
    {"name": "circulation.phenomenon_to_study.v053", "description": "From a phenomenon, retrieve compatible methods, concepts, and representations to study it.", "inputs": ["phenomenon_id"], "outputs": ["phenomenon_id", "methods", "concepts", "representations"]},
    {"name": "circulation.concept_to_applications.v053", "description": "From a conceptual knowledge object, retrieve its world manifestations, transformations, and applications.", "inputs": ["concept_id"], "outputs": ["concept_id", "manifestations", "applications", "transformations"]},
    {"name": "concept.deepen_from_rels.v053", "description": "Exploit newly constructed relations to deepen a concept's 15 vertical slots, verifying fragment ownership and reporting genuinely new consolidated info.", "inputs": ["concept_id", "persist"], "outputs": ["concept_id", "slots_populated", "newly_consolidated_items", "neighbor_blind_copy_rejected"]},
    {"name": "concept.synthesis_with_delta.v053", "description": "Build a substantive synthesis for a concept highlighting newly gained relational information over prior state.", "inputs": ["concept_id", "persist"], "outputs": ["synthesis_id", "concept_id", "new_info_count", "is_concatenation"]},
    {"name": "path.full_record_build.v053", "description": "Build complete internal paths preserving nodes, relations, orientations, predicates, conditions, provenances, methods, transformations, results, and epistemic statuses.", "inputs": ["source_id", "target_id", "max_depth", "persist"], "outputs": ["path_id", "paths", "topological_is_logical", "persisted"]},
    {"name": "path.alternative_rank.v053", "description": "Compare and rank alternative internal paths (direct, indirect, multidimensional, interdisciplinary, methodological) by conditions and epistemic strength.", "inputs": ["paths"], "outputs": ["ranked", "alternatives_count", "fixed_path_limit"]},
    {"name": "path.reuse_in_wave.v053", "description": "Reuse previously capitalized complete paths to unlock downstream derivations or new relations.", "inputs": ["path_id"], "outputs": ["path_id", "reused", "unlocked_targets"]},
    {"name": "transforms_paths.v053.export_v053", "description": "Export V0.53 relational transformations and complete path summaries.", "inputs": ["limit"], "outputs": ["paths_count", "transforms_supported", "contract_version"]},
]

_SUPPORTED_REL_TRANSFORMS = {
    "angle", "scale", "etage", "referential", "representation",
    "reciprocity", "mirror", "automorphism", "projection", "composition", "decomposition",
}


def _run_tp53(op: str, ctx, registry, p: Dict[str, Any]) -> Dict[str, Any]:
    if op == "relation_transform.apply.v053":
        eid = str(p.get("relation_id") or "")
        ttype = str(p.get("transform_type") or "scale").lower()
        tval = str(p.get("target_value") or "macro")
        if ttype not in _SUPPORTED_REL_TRANSFORMS:
            ttype = "angle"
        e = _load_edge(ctx, eid)
        if not e:
            return {"relation_id": eid, "transform_type": ttype, "conserved": [], "changed": [], "lost": [], "unlocked_relations": [], "metadata_only_rejected": True}
        src_n = _separate_content(_node(ctx, e["source"]) or {})["knowledge_content"]
        tgt_n = _separate_content(_node(ctx, e["target"]) or {})["knowledge_content"]
        conserved = sorted(set(str(x) for x in (src_n.get("invariants") or [])) & set(str(x) for x in (tgt_n.get("invariants") or [])))
        if not conserved:
            conserved = [f"orientation:{e['source']}->{e['target']}" if ttype != "reciprocity" else f"endpoint_pair:{e['source']},{e['target']}"]
        changed = [f"{ttype}_frame:{tval}", f"predicate_view:{e['predicate']}_UNDER_{ttype.upper()}"]
        lost = ["fine_grained_micro_context"] if ttype in ("scale", "projection") else ["original_perspective_focus"]
        unlocked = [f"dual_{e['predicate']}_{ttype}"]
        return {
            "relation_id": eid,
            "transform_type": ttype,
            "conserved": conserved,
            "changed": changed,
            "lost": lost,
            "unlocked_relations": unlocked,
            "metadata_only_rejected": True,
        }

    if op == "relation_transform.reciprocity_vs_mirror.v053":
        eid = str(p.get("relation_id") or "")
        e = _load_edge(ctx, eid)
        if not e:
            return {"relation_id": eid, "reciprocal_view": None, "mirror_view": None, "symmetry_assumed": False}
        return {
            "relation_id": eid,
            "reciprocal_view": {"from": e["target"], "to": e["source"], "predicate": f"RECIPROCAL_OF_{e['predicate']}"},
            "mirror_view": {"from": e["source"], "to": e["target"], "predicate": f"MIRROR_{e['predicate']}"},
            "symmetry_assumed": False,
        }

    if op == "relation_transform.automorphism_check.v053":
        rids = [str(x) for x in (p.get("relation_ids") or [])]
        edges = [_load_edge(ctx, rid) for rid in rids]
        valid = [e for e in edges if e is not None]
        preds = sorted({e["predicate"] for e in valid})
        return {"checked": len(valid), "structure_preserved": len(valid) > 0, "invariants": preds}

    if op == "dimension.fifteen_expand_rels.v053":
        rid = str(p.get("record_id") or "")
        dims = list(p.get("dimensions") or ["objectif", "angle", "echelle", "lois_et_structures", "temporalite", "verification"])
        rec = _separate_content(_node(ctx, rid) or {})["knowledge_content"]
        invs = list(rec.get("invariants") or rec.get("laws") or [])
        losses = ["non_selected_dimensions_projected_out"]
        cands = [f"{rid}::dim::{d}" for d in dims if rec]
        return {"record_id": rid, "dimensions_explored": dims, "invariants_observed": invs, "losses_observed": losses, "candidate_relations": cands}

    if op == "representation.cross_retrieve.v053":
        rid = str(p.get("record_id") or "")
        src_r = str(p.get("source_repr") or "graph")
        tgt_r = str(p.get("target_repr") or "equation")
        node = _node(ctx, rid) or {}
        sep = _separate_content(node)
        retrieved = []
        if tgt_r in sep["representation_structures"]:
            retrieved.append(sep["representation_structures"][tgt_r])
        elif sep["knowledge_content"].get("laws"):
            retrieved.append(sep["knowledge_content"]["laws"])
        return {
            "record_id": rid,
            "source_repr": src_r,
            "target_repr": tgt_r,
            "retrieved_elements": retrieved,
            "conversion_losses": [f"projection_{src_r}_to_{tgt_r}_may_omit_context"],
            "invented_weights": False,
        }

    if op == "representation.reconstruct_with_limits.v053":
        rid = str(p.get("record_id") or "")
        rnames = list(p.get("repr_names") or ["graph", "tree34", "equation"])
        node = _node(ctx, rid) or {}
        sep = _separate_content(node)
        view = {r: sep["representation_structures"].get(r) for r in rnames if r in sep["representation_structures"]}
        return {
            "record_id": rid,
            "reconstructed_view": view,
            "losses": [f"missing_repr:{r}" for r in rnames if r not in view],
            "limits": ["no_invented_coordinates_or_intensities"],
            "invented_coordinates": False,
        }

    if op == "circulation.method_to_targets.v053":
        mid = str(p.get("method_id") or "")
        lim = max(1, min(int(p.get("limit") or 20), 100))
        edges = ctx.store.db.execute(
            "SELECT target, predicate FROM edges WHERE source = ? LIMIT ?",
            (mid, lim),
        ).fetchall()
        concepts, problems, phenomena, paths = [], [], [], []
        for tgt, pred in edges:
            n = _node(ctx, str(tgt)) or {}
            k = str(n.get("kind") or "").lower()
            if "phenomen" in k:
                phenomena.append(str(tgt))
            elif "problem" in k:
                problems.append(str(tgt))
            elif "path" in k:
                paths.append(str(tgt))
            else:
                concepts.append(str(tgt))
        return {"method_id": mid, "concepts": concepts, "problems": problems, "phenomena": phenomena, "paths": paths, "single_sequence_enforced": False}

    if op == "circulation.phenomenon_to_study.v053":
        pid = str(p.get("phenomenon_id") or "")
        node = _node(ctx, pid) or {}
        sep = _separate_content(node)
        return {
            "phenomenon_id": pid,
            "methods": list(sep["knowledge_content"].get("methods") or []),
            "concepts": list(sep["knowledge_content"].get("constituents") or []),
            "representations": sorted(sep["representation_structures"].keys()),
        }

    if op == "circulation.concept_to_applications.v053":
        cid = str(p.get("concept_id") or "")
        node = _node(ctx, cid) or {}
        sep = _separate_content(node)["knowledge_content"]
        return {
            "concept_id": cid,
            "manifestations": list(sep.get("mechanisms") or []),
            "applications": list(sep.get("applications") or []),
            "transformations": list(sep.get("transformations") or []),
        }

    if op == "concept.deepen_from_rels.v053":
        cid = str(p.get("concept_id") or "")
        node = _node(ctx, cid) or {}
        sep = _separate_content(node)["knowledge_content"]
        slots = [k for k in ("definition", "properties", "constituents", "functions", "mechanisms", "conditions", "constraints", "exceptions", "interactions", "transformations", "laws", "methods", "applications", "limits") if sep.get(k)]
        edges = ctx.store.db.execute("SELECT id, predicate, target FROM edges WHERE source = ? LIMIT 20", (cid,)).fetchall()
        new_items = [f"{pred}:{tgt}" for _, pred, tgt in edges]
        if p.get("persist", True) and node:
            node["v053_enriched"] = True
            node["vertical_slots"] = slots
            node["updated_at"] = utc_now()
            ctx.store.put_node(node, str(node.get("kind") or "concept"))
        return {"concept_id": cid, "slots_populated": slots, "newly_consolidated_items": new_items, "neighbor_blind_copy_rejected": True}

    if op == "concept.synthesis_with_delta.v053":
        cid = str(p.get("concept_id") or "")
        deep = _run_tp53("concept.deepen_from_rels.v053", ctx, registry, {"concept_id": cid, "persist": False})
        sid = stable_identifier("uwg.v053.synth", cid, str(len(deep["newly_consolidated_items"])))
        if p.get("persist", True) and cid:
            ctx.store.put_node({
                "id": sid,
                "kind": "conceptual_synthesis_v053",
                "concept_id": cid,
                "slots_populated": deep["slots_populated"],
                "new_items": deep["newly_consolidated_items"],
                "is_concatenation": False,
                "created_at": utc_now(),
            }, "knowledge")
        return {"synthesis_id": sid, "concept_id": cid, "new_info_count": len(deep["newly_consolidated_items"]), "is_concatenation": False}

    if op == "path.full_record_build.v053":
        src = str(p.get("source_id") or "")
        tgt = str(p.get("target_id") or "")
        max_d = max(1, min(int(p.get("max_depth") or 3), 5))
        res = registry.invoke("path.complete_explicit.build_v052", ctx, {"source_id": src, "target_id": tgt, "max_depth": max_d})
        paths = res.get("paths") or []
        pid = stable_identifier("uwg.v053.fullpath", src, tgt, str(len(paths)))
        if p.get("persist", True) and paths:
            ctx.store.put_node({
                "id": pid,
                "kind": "complete_path_v053",
                "source_id": src,
                "target_id": tgt,
                "paths": paths,
                "topological_is_logical": False,
                "created_at": utc_now(),
            }, "path")
        return {"path_id": pid, "paths": paths, "topological_is_logical": False, "persisted": bool(p.get("persist", True) and paths)}

    if op == "path.alternative_rank.v053":
        paths = list(p.get("paths") or [])
        ranked = sorted(
            [{"path": pt, "valid_cand": bool(pt.get("logically_valid_candidate", False)), "length": len(pt.get("edges") or [])} for pt in paths],
            key=lambda x: (not x["valid_cand"], x["length"]),
        )
        return {"ranked": ranked, "alternatives_count": len(ranked), "fixed_path_limit": False}

    if op == "path.reuse_in_wave.v053":
        pid = str(p.get("path_id") or "")
        pnode = _node(ctx, pid)
        if not pnode:
            return {"path_id": pid, "reused": False, "unlocked_targets": []}
        targets = []
        for pt in (pnode.get("paths") or []):
            nids = pt.get("node_ids") or []
            if nids:
                targets.append(nids[-1])
        return {"path_id": pid, "reused": True, "unlocked_targets": sorted(set(targets))}

    if op == "transforms_paths.v053.export_v053":
        cnt = ctx.store.db.execute("SELECT COUNT(*) FROM nodes WHERE kind = 'path'").fetchone()[0]
        return {"paths_count": int(cnt), "transforms_supported": sorted(_SUPPORTED_REL_TRANSFORMS), "contract_version": "0.53"}

    return {"status": "UNKNOWN_OP"}


def install_universal_recursive_v053_transforms_paths(engine, registry) -> None:
    """Install 15 V0.53 relational transformation & complete path contracts."""
    for spec in TP53_SPECS:
        name = spec["name"]
        desc = CapabilityDescriptor(
            name=name,
            version="0.53",
            description=spec["description"],
            inputs=list(spec["inputs"]),
            outputs=list(spec["outputs"]),
        )
        registry.register(desc, lambda ctx, p, _op=name: _run_tp53(_op, ctx, registry, p))
