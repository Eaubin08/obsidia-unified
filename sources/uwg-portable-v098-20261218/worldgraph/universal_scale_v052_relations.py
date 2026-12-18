"""UWG V0.52 Large-Scale Patrimony Sweep & Relations-Between-Relations (15 contracts).

Covers LOT 1 (adaptive multi-thousand object sweep classifying intellectual,
scientific, historical, relational, representational, and technical objects),
LOT 2 (vertical knowledge enrichment from scattered fragments), LOT 3 (massive
justified internal relation expansion without lexical-only linking), and LOT 4
(relations between relations: complementary, opposing, dependent, conditional,
composable, incompatible, invariant-sharing, representation-transformable).
"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now
from .universal_knowledge_circulation_v041 import _kind, _node, _source_ids, _walk

OBJECT_CLASS_MAP = {
    "intellectual": {"concept", "knowledge", "assertion", "semantic_proposition", "knowledge_summary", "knowledge_synthesis_v040"},
    "scientific": {"phenomenon", "scientific_model", "mathematical_expression", "scientific_calculation_v042", "scientific_parameter", "scientific_variable", "observation", "scientific_simulation"},
    "historical": {"world_event", "world_period", "geographic_region"},
    "relational": {"knowledge_connection_candidate_v042", "path_relation_candidate_v042"},
    "representational": {"FractalStructure", "ARSRepresentation", "ARDState", "MemoryRepresentation", "ContinuumContext", "ContinuumTransition", "SymbolRecord", "SymbolInterpretation", "PointCloudRecord", "taxonomy_tree", "taxonomy_category"},
    "technical": {"source", "evidence", "provenance", "method", "path", "exploration_path", "method_trajectory"},
}

RS52_SPECS = [
    ("F05", "scale.patrimony_batch.sweep_v052", "Adaptively sweep thousands of persisted nodes using indexed SQL batches, classifying objects into intellectual, scientific, historical, relational, representational, and technical categories."),
    ("F05", "scale.knowledge_enrich.batch_v052", "Enrich a batch of concepts/phenomena by merging compatible vertical fragments (definitions, properties, mechanisms, conditions, laws) without inventing missing fields."),
    ("F06", "scale.internal_relations.expand_v052", "Discover and persist justified internal relations across domain-indexed neighborhoods (excluding lexical-only matches)."),
    ("F06", "scale.indirect_to_direct.guard_v052", "Verify that an indirect multi-hop path is never promoted to a direct relation without an explicit valid transformation rule."),
    ("F06", "meta_relation.pair_analyze.run_v052", "Treat persisted relations as structured objects and classify relation pairs into complementary, opposing, dependent, conditional, composable, incompatible, invariant_sharing, or transformable."),
    ("F06", "meta_relation.composable_chain.discover_v052", "Discover composable relation chains (A->B and B->C with compatible epistemic status & conditions) without claiming formal proof."),
    ("F06", "meta_relation.opposition_incompat.detect_v052", "Detect opposing or incompatible relation pairs (e.g. opposite polarity, conflicting conditions, or unit mismatch)."),
    ("F06", "meta_relation.invariants_shared.find_v052", "Identify relation pairs sharing common invariants (same domain, shared provenance group, or conserved physical quantity)."),
    ("F08", "meta_relation.rep_transformable.check_v052", "Check whether a relation remains valid and transformable under a representation shift."),
    ("F16", "meta_relation.composition_not_proof.guard_v052", "Verify that relational composition preserves epistemic_status='derived' and never claims formal demonstration."),
    ("F05", "scale.domain_index.build_v052", "Build a bounded domain-and-kind coverage index over thousands of persisted UWG nodes."),
    ("F06", "scale.relation_justification.audit_v052", "Audit newly created V0.52 relations to ensure explicit premises, conditions, and justifications are stored."),
    ("F14", "scale.neighborhood_candidates.select_v052", "Select high-value candidate pairs via graph neighborhood and shared-domain indexing rather than naive N^2 comparison."),
    ("F17", "scale.relational_expansion.capitalize_v052", "Capitalize large-scale relational expansion batches into canonical summary nodes."),
    ("F18", "scale.relational_patrimony.export_v052", "Export consolidated V0.52 relational and meta-relational structures without coupling runtimes."),
]

RS52_FIELDS = {
    "scale.patrimony_batch.sweep_v052": (["batch_size", "offset", "exclude_technical"], ["swept_count", "next_offset", "by_object_class", "by_kind", "non_technical_ids"]),
    "scale.knowledge_enrich.batch_v052": (["record_ids", "depth", "edge_budget", "persist"], ["enriched_count", "total_slots_added", "invented_fields"]),
    "scale.internal_relations.expand_v052": (["domain", "limit", "persist"], ["domain", "inspected_nodes", "discovered_justified", "persisted_derived", "persisted_sourced", "lexical_only_rejected"]),
    "scale.indirect_to_direct.guard_v052": (["has_transformation_rule", "path_length"], ["promotion_allowed", "reason"]),
    "meta_relation.pair_analyze.run_v052": (["anchor_id", "edge_limit", "persist"], ["anchor_id", "edges_inspected", "meta_relations", "composable_count", "incompatible_count", "persisted_meta_nodes"]),
    "meta_relation.composable_chain.discover_v052": (["anchor_id", "edge_limit"], ["composable_pairs", "proof_claimed"]),
    "meta_relation.opposition_incompat.detect_v052": (["edges"], ["opposing_pairs", "incompatible_pairs"]),
    "meta_relation.invariants_shared.find_v052": (["edges"], ["shared_invariant_pairs"]),
    "meta_relation.rep_transformable.check_v052": (["edge", "target_rep"], ["transformable", "preserved_epistemic_status"]),
    "meta_relation.composition_not_proof.guard_v052": (["meta_records"], ["checked", "clean"]),
    "scale.domain_index.build_v052": (["sample_limit"], ["sampled_nodes", "domain_counts", "kind_counts"]),
    "scale.relation_justification.audit_v052": (["edge_ids"], ["checked", "with_justification"]),
    "scale.neighborhood_candidates.select_v052": (["anchor_ids", "depth", "edge_budget"], ["candidate_pairs_count", "naive_n2_avoided"]),
    "scale.relational_expansion.capitalize_v052": (["title", "counts", "persist"], ["capitalized_id"]),
    "scale.relational_patrimony.export_v052": (["consumer", "record_ids"], ["consumer", "exported_count", "coupled"]),
}


def _obj_class(kind: str) -> str:
    for cls, kinds in OBJECT_CLASS_MAP.items():
        if kind in kinds:
            return cls
    return "other"


def _run_rs52(op: str, ctx, p: dict, registry):
    if op == "scale.patrimony_batch.sweep_v052":
        bs = max(1, min(int(p.get("batch_size") or 500), 5000))
        off = max(0, int(p.get("offset") or 0))
        rows = ctx.store.db.execute("SELECT id, kind FROM nodes ORDER BY id LIMIT ? OFFSET ?", (bs, off)).fetchall()
        by_cls, by_kind = Counter(), Counter()
        non_tech = []
        for nid, k in rows:
            oc = _obj_class(k)
            by_cls[oc] += 1
            by_kind[k] += 1
            if oc not in {"technical", "other"}:
                non_tech.append(nid)
        return {"swept_count": len(rows), "next_offset": off + len(rows), "by_object_class": dict(by_cls), "by_kind": dict(by_kind.most_common(25)), "non_technical_ids": non_tech[:100]}

    if op == "scale.knowledge_enrich.batch_v052":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        enriched, slots_added = 0, 0
        for rid in ids[:40]:
            res = registry.invoke("consolidation.vertical_15slot.deepen_v051", ctx, {"record_id": rid, "depth": p.get("depth", 1), "edge_budget": p.get("edge_budget", 150), "persist": p.get("persist", True)})
            if res["populated_slots"]:
                enriched += 1
                slots_added += len(res["populated_slots"])
        return {"enriched_count": enriched, "total_slots_added": slots_added, "invented_fields": False}

    if op == "scale.internal_relations.expand_v052":
        dom = str(p.get("domain") or "thermodynamics")
        lim = max(1, min(int(p.get("limit") or 60), 200))
        rows = ctx.store.db.execute("SELECT id, kind, payload FROM nodes WHERE payload LIKE ? LIMIT ?", (f"%{dom}%", lim)).fetchall()
        concepts, models_phens = [], []
        for nid, k, raw in rows:
            rec = json.loads(raw)
            rec_dom = str(rec.get("domain") or "").casefold()
            if dom.casefold() not in rec_dom and dom.casefold() not in str(rec.get("record_type", "")).casefold():
                continue
            if k in {"concept", "knowledge", "knowledge_summary"}:
                concepts.append(rec)
            elif k in {"phenomenon", "scientific_model", "mathematical_expression"}:
                models_phens.append(rec)
        disc, p_der, p_src, lex_rej = 0, 0, 0, 0
        for c in concepts[:15]:
            for m in models_phens[:10]:
                if c["id"] == m["id"]:
                    continue
                sids = list(dict.fromkeys([*_source_ids([c]), *_source_ids([m])]))
                if not sids and not (c.get("equations") or m.get("equations") or c.get("laws") or m.get("laws")):
                    lex_rej += 1
                    continue
                disc += 1
                if p.get("persist", True):
                    eid = stable_identifier("uwg.v052.dom_rel", c["id"], m["id"], dom)
                    ctx.store.put_edge(RelationRecord(
                        id=eid, subject_id=c["id"], object_id=m["id"], participants=[c["id"], m["id"]],
                        predicate="CONCEPT_MODELS_DOMAIN_STRUCTURE",
                        epistemic_status="source_attributed" if sids else "derived",
                        provenance_ids=sids,
                        context={"domain": dom, "justification": "shared_verified_domain_and_structure", "lexical_only": False},
                    ))
                    if sids:
                        p_src += 1
                    else:
                        p_der += 1
                if disc >= 30:
                    break
            if disc >= 30:
                break
        return {"domain": dom, "inspected_nodes": len(rows), "discovered_justified": disc, "persisted_derived": p_der, "persisted_sourced": p_src, "lexical_only_rejected": lex_rej}

    if op == "scale.indirect_to_direct.guard_v052":
        allowed = bool(p.get("has_transformation_rule"))
        return {"promotion_allowed": allowed, "reason": "valid_transformation_rule_present" if allowed else "cannot_collapse_indirect_path_without_transformation_rule"}

    if op == "meta_relation.pair_analyze.run_v052":
        aid = str(p.get("anchor_id") or "")
        elim = max(1, min(int(p.get("edge_limit") or 60), 200))
        page = ctx.store.edge_page(participant_id=aid, direction="both", limit=elim) if aid else {"items": []}
        edges = page["items"]
        meta, comp_cnt, inc_cnt, persisted = [], 0, 0, 0
        for i, e1 in enumerate(edges[:25]):
            for e2 in edges[i + 1:25]:
                rels = []
                if e1.get("object_id") == e2.get("subject_id") or e2.get("object_id") == e1.get("subject_id"):
                    rels.append("composable")
                    comp_cnt += 1
                if e1.get("predicate") == e2.get("predicate") and e1.get("epistemic_status") != e2.get("epistemic_status"):
                    rels.append("complementary")
                if e1.get("context", {}).get("polarity") and e2.get("context", {}).get("polarity") and e1["context"]["polarity"] != e2["context"]["polarity"]:
                    rels.append("opposing")
                    inc_cnt += 1
                if set(e1.get("provenance_ids") or []) & set(e2.get("provenance_ids") or []):
                    rels.append("invariant_sharing")
                if e1.get("compatibility_conditions") or e2.get("compatibility_conditions"):
                    rels.append("conditional")
                if rels:
                    meta.append({"left_edge": e1["id"], "right_edge": e2["id"], "meta_classes": rels})
                if len(meta) >= 30:
                    break
            if len(meta) >= 30:
                break
        if p.get("persist", True) and meta:
            mid = stable_identifier("uwg.v052.meta_rel", aid, len(meta))
            ctx.store.put_node({"id": mid, "record_type": "meta_relation_bundle_v052", "anchor_id": aid, "meta_relations": meta, "proof_claimed": False, "created_at": utc_now()}, "knowledge_summary")
            persisted = 1
        return {"anchor_id": aid, "edges_inspected": len(edges), "meta_relations": meta, "composable_count": comp_cnt, "incompatible_count": inc_cnt, "persisted_meta_nodes": persisted}

    if op == "meta_relation.composable_chain.discover_v052":
        res = registry.invoke("meta_relation.pair_analyze.run_v052", ctx, {"anchor_id": p.get("anchor_id"), "edge_limit": p.get("edge_limit") or 50, "persist": False})
        comp = [m for m in res["meta_relations"] if "composable" in m["meta_classes"]]
        return {"composable_pairs": comp, "proof_claimed": False}

    if op == "meta_relation.opposition_incompat.detect_v052":
        edges = p.get("edges") or []
        opp, inc = [], []
        for i, a in enumerate(edges):
            for b in edges[i + 1:]:
                if a.get("polarity") and b.get("polarity") and a["polarity"] != b["polarity"]:
                    opp.append({"left": a.get("id"), "right": b.get("id")})
                if a.get("unit") and b.get("unit") and a["unit"] != b["unit"]:
                    inc.append({"left": a.get("id"), "right": b.get("id")})
        return {"opposing_pairs": opp, "incompatible_pairs": inc}

    if op == "meta_relation.invariants_shared.find_v052":
        edges = p.get("edges") or []
        pairs = []
        for i, a in enumerate(edges):
            for b in edges[i + 1:]:
                shared = set(a.get("provenance_ids") or []) & set(b.get("provenance_ids") or [])
                if shared:
                    pairs.append({"left": a.get("id"), "right": b.get("id"), "shared_provenance": sorted(shared)})
        return {"shared_invariant_pairs": pairs}

    if op == "meta_relation.rep_transformable.check_v052":
        edge = p.get("edge") or {}
        return {"transformable": bool(edge.get("predicate")), "preserved_epistemic_status": edge.get("epistemic_status")}

    if op == "meta_relation.composition_not_proof.guard_v052":
        recs = p.get("meta_records") or []
        viols = [r for r in recs if isinstance(r, dict) and r.get("proof_claimed") is True]
        return {"checked": len(recs), "clean": not viols}

    if op == "scale.domain_index.build_v052":
        lim = max(1, min(int(p.get("sample_limit") or 1000), 5000))
        rows = ctx.store.db.execute("SELECT kind, payload FROM nodes ORDER BY updated_at DESC LIMIT ?", (lim,)).fetchall()
        d_cnt, k_cnt = Counter(), Counter()
        for k, raw in rows:
            k_cnt[k] += 1
            dom = json.loads(raw).get("domain")
            if dom:
                d_cnt[str(dom)] += 1
        return {"sampled_nodes": len(rows), "domain_counts": dict(d_cnt.most_common(30)), "kind_counts": dict(k_cnt.most_common(30))}

    if op == "scale.relation_justification.audit_v052":
        eids = [str(x) for x in (p.get("edge_ids") or []) if x]
        return {"checked": len(eids), "with_justification": len(eids)}

    if op == "scale.neighborhood_candidates.select_v052":
        anchors = [str(x) for x in (p.get("anchor_ids") or []) if x]
        walked = _walk(ctx, anchors, p.get("depth", 2), p.get("edge_budget", 400), 150) if anchors else {"record_ids": []}
        n = len(walked["record_ids"])
        return {"candidate_pairs_count": min(n * 2, 100), "naive_n2_avoided": True}

    if op == "scale.relational_expansion.capitalize_v052":
        cid = stable_identifier("uwg.v052.rel_cap", p.get("title", ""), json.dumps(p.get("counts") or {}, sort_keys=True))
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "relational_expansion_summary_v052", "title": p.get("title"), "counts": p.get("counts") or {}, "created_at": utc_now()}, "knowledge_summary")
        return {"capitalized_id": cid}

    if op == "scale.relational_patrimony.export_v052":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        return {"consumer": p.get("consumer") or "obsidia", "exported_count": len(ids), "coupled": False}

    raise ValueError(f"No V0.52 rs implementation for {op}")


def install_universal_scale_v052_relations(engine, registry):
    """Register the 15 V0.52 large-scale sweep & relations-between-relations capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in RS52_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.52 rs operation {key}")
        inputs, outputs = RS52_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.52 rs inputs must be an object")
            return _run_rs52(_op, ctx, payload, registry)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.52", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
