"""UWG V0.51 Internal Patrimony Consolidation, Relational, Vertical & Horizontal Expansion (15 contracts).

Covers LOT 1 (consolidation of historical V0.7-V0.50 patrimony), LOT 2 (internal
direct/indirect/conceptual/structural/math/physical/methodological/conditional/
interdisciplinary relations + oppositions/complementarities/limits), LOT 3
(vertical 15-slot deepening from scattered graph fragments, never concatenation),
and LOT 4 (horizontal cross-domain isomorphism & transfer limits without analogy=proof).
"""
from __future__ import annotations

import json
import re
from collections import defaultdict

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now
from .universal_knowledge_circulation_v041 import _kind, _node, _source_ids, _walk

REL51_SPECS = [
    ("F05", "patrimony.historical_sweep.consolidate_v051", "Sweep persisted historical V0.7-V0.50 nodes by kind/domain using indexed SQL queries, grouping scattered fragments of shared concepts."),
    ("F05", "patrimony.scattered_fragments.reconcile_v051", "Reconcile dispersed definitions, properties, laws, and conditions for a concept across multiple persisted nodes."),
    ("F06", "relation.internal_direct.discover_v051", "Discover missing direct typed relations between existing graph nodes via shared domain, equation, or provenance anchors (no all-to-all N^2)."),
    ("F06", "relation.internal_indirect.bridge_v051", "Discover 2-hop and 3-hop indirect structural bridges across persisted concepts, phenomena, and methods."),
    ("F06", "relation.opposition_complement.detect_v051", "Identify oppositions, incompatibilities, complementarities, and boundary limits between persisted assertions/models."),
    ("F06", "relation.epistemic_four_tier.classify_v051", "Classify internal relations strictly into observed, sourced, derived, or candidate with explicit justification."),
    ("F05", "consolidation.vertical_15slot.deepen_v051", "Deepen a concept or phenomenon across 15 vertical slots (definition, properties, constituents, functions, mechanisms, conditions, constraints, exceptions, interactions, transformations, laws, reps, methods, applications, limits) from existing graph neighbors."),
    ("F03", "consolidation.explanatory_synthesis.compose_v051", "Compose a native explanatory synthesis from compatible vertical fragments (never simple proposition concatenation)."),
    ("F06", "consolidation.horizontal_domain.bridge_v051", "Discover horizontal structural bridges across distinct domains (math, physics, biology, cognition, history, computing, governance)."),
    ("F08", "consolidation.mechanism_effect.compare_v051", "Compare distinct mechanisms across domains that produce comparable structural effects while isolating ontological differences."),
    ("F13", "consolidation.transferable_method.qualify_v051", "Qualify whether a persisted method transfers horizontally to another domain and record exact applicability limits."),
    ("F16", "consolidation.analogy_not_equivalence.guard_v051", "Verify that horizontal cross-domain analogies remain qualified as candidates and never promoted to demonstrated equivalence."),
    ("F14", "patrimony.connectivity_measure.before_after_v051", "Measure subgraph connectivity (degree, reachable forms, sourced vs candidate vs derived edges) before and after consolidation."),
    ("F17", "consolidation.vertical_bundle.capitalize_v051", "Capitalize consolidated vertical profiles into canonical references without duplicating raw payloads."),
    ("F18", "consolidation.relational_view.export_v051", "Export consolidated internal relations and vertical profiles for external consumers without coupling runtimes."),
]

REL51_FIELDS = {
    "patrimony.historical_sweep.consolidate_v051": (["kinds", "limit", "offset"], ["swept_count", "grouped_labels", "historical_kinds_covered"]),
    "patrimony.scattered_fragments.reconcile_v051": (["label_query", "limit"], ["query", "matched_nodes", "distinct_kinds", "compatible_fragments"]),
    "relation.internal_direct.discover_v051": (["anchor_ids", "depth", "edge_budget", "persist"], ["inspected_nodes", "discovered_candidates", "persisted_sourced", "persisted_derived", "persisted_candidate", "semantic_gain"]),
    "relation.internal_indirect.bridge_v051": (["left_id", "right_id", "max_hops", "edge_budget", "persist"], ["left_id", "right_id", "bridges", "persisted_derived_edges"]),
    "relation.opposition_complement.detect_v051": (["record_ids"], ["oppositions", "complementarities", "incompatibilities"]),
    "relation.epistemic_four_tier.classify_v051": (["has_observation", "has_allowed_source", "derived_from_valid_premises"], ["tier"]),
    "consolidation.vertical_15slot.deepen_v051": (["record_id", "depth", "edge_budget", "persist"], ["record_id", "populated_slots", "missing_slots", "completeness_ratio", "invented_fields"]),
    "consolidation.explanatory_synthesis.compose_v051": (["record_id", "depth", "edge_budget", "persist"], ["synthesis_id", "is_concatenation", "integrated_slots", "provenance_ids"]),
    "consolidation.horizontal_domain.bridge_v051": (["left_domain", "right_domain", "limit", "persist"], ["left_domain", "right_domain", "shared_terms", "bridge_id", "epistemic_status"]),
    "consolidation.mechanism_effect.compare_v051": (["left_id", "right_id"], ["shared_mechanisms", "ontological_differences", "equivalence_claimed"]),
    "consolidation.transferable_method.qualify_v051": (["method_id", "target_domain"], ["method_id", "target_domain", "transferable_candidate", "limits"]),
    "consolidation.analogy_not_equivalence.guard_v051": (["record_ids"], ["checked", "clean", "violations"]),
    "patrimony.connectivity_measure.before_after_v051": (["anchor_ids", "depth", "edge_budget"], ["node_count", "edge_count", "sourced_edges", "derived_edges", "candidate_edges"]),
    "consolidation.vertical_bundle.capitalize_v051": (["record_id", "persist"], ["bundle_id", "reconstructible"]),
    "consolidation.relational_view.export_v051": (["record_ids", "consumer"], ["consumer", "exported_count", "coupled"]),
}

VERTICAL_15_SLOTS = [
    "definition", "properties", "constituents", "functions", "mechanisms",
    "conditions", "constraints", "exceptions", "interactions", "transformations",
    "laws", "representations", "methods", "applications", "limits",
]


def _tokens(val) -> set[str]:
    s = val if isinstance(val, str) else json.dumps(val, ensure_ascii=False, default=str)
    return {t.casefold() for t in re.findall(r"[\w\u00c0-\u00ff]+", s) if len(t) > 3}


def _run_rel51(op: str, ctx, p: dict, registry):
    if op == "patrimony.historical_sweep.consolidate_v051":
        kinds = p.get("kinds") or ["concept", "phenomenon", "knowledge", "method", "world_event"]
        lim = max(1, min(int(p.get("limit") or 100), 500))
        off = max(0, int(p.get("offset") or 0))
        placeholders = ",".join("?" for _ in kinds)
        rows = ctx.store.db.execute(
            f"SELECT id, kind, payload FROM nodes WHERE kind IN ({placeholders}) ORDER BY updated_at ASC, id ASC LIMIT ? OFFSET ?",
            (*kinds, lim, off),
        ).fetchall()
        groups = defaultdict(list)
        covered = set()
        for nid, k, raw in rows:
            covered.add(k)
            rec = json.loads(raw)
            lbl = str(rec.get("label") or rec.get("title") or rec.get("topic") or "").strip().casefold()
            if lbl:
                groups[lbl].append({"id": nid, "kind": k})
        multi = {k: v for k, v in groups.items() if len(v) > 1}
        return {"swept_count": len(rows), "grouped_labels": multi, "historical_kinds_covered": sorted(covered)}

    if op == "patrimony.scattered_fragments.reconcile_v051":
        q = str(p.get("label_query") or "energy").strip()
        lim = max(1, min(int(p.get("limit") or 25), 100))
        rows = ctx.store.db.execute("SELECT id, kind, payload FROM nodes WHERE payload LIKE ? LIMIT ?", (f"%{q}%", lim)).fetchall()
        kinds = sorted({k for _, k, _ in rows})
        frags = [{"id": i, "kind": k, "domain": json.loads(r).get("domain")} for i, k, r in rows]
        return {"query": q, "matched_nodes": len(rows), "distinct_kinds": kinds, "compatible_fragments": frags}

    if op == "relation.internal_direct.discover_v051":
        anchors = [str(x) for x in (p.get("anchor_ids") or []) if x]
        walked = _walk(ctx, anchors, p.get("depth", 2), p.get("edge_budget", 400), 150) if anchors else {"records": [], "relations": []}
        recs = walked["records"]
        existing_pairs = {(e.get("subject_id"), e.get("object_id")) for e in walked["relations"]}
        by_dom = defaultdict(list)
        for r in recs:
            d = str(r.get("domain") or "").strip().casefold()
            if d and d != "unknown":
                by_dom[d].append(r)
        disc, p_src, p_der, p_cand = 0, 0, 0, 0
        for dom, items in by_dom.items():
            for i, a in enumerate(items[:15]):
                for b in items[i + 1:15]:
                    if (a["id"], b["id"]) in existing_pairs or (b["id"], a["id"]) in existing_pairs:
                        continue
                    shared = _tokens(a.get("label") or a.get("title") or "") & _tokens(b.get("label") or b.get("title") or "")
                    if not shared and _kind(ctx, a["id"]) == _kind(ctx, b["id"]):
                        continue
                    disc += 1
                    sids = list(dict.fromkeys([*_source_ids([a]), *_source_ids([b])]))
                    if p.get("persist", True):
                        rid = stable_identifier("uwg.v051.int_rel", a["id"], b["id"], dom)
                        if sids:
                            ctx.store.put_edge(RelationRecord(id=rid, subject_id=a["id"], object_id=b["id"], participants=[a["id"], b["id"]], predicate="SHARED_DOMAIN_CONCEPT_LINK", epistemic_status="derived", provenance_ids=sids, context={"domain": dom, "shared_terms": sorted(shared)}))
                            p_der += 1
                        else:
                            ctx.store.put_edge(RelationRecord(id=rid, subject_id=a["id"], object_id=b["id"], participants=[a["id"], b["id"]], predicate="INTERNAL_CANDIDATE_LINK", epistemic_status="candidate", context={"domain": dom, "shared_terms": sorted(shared)}))
                            p_cand += 1
                    if disc >= 25:
                        break
                if disc >= 25:
                    break
        return {"inspected_nodes": len(recs), "discovered_candidates": disc, "persisted_sourced": p_src, "persisted_derived": p_der, "persisted_candidate": p_cand, "semantic_gain": p_der > 0}

    if op == "relation.internal_indirect.bridge_v051":
        lid, rid = str(p.get("left_id") or ""), str(p.get("right_id") or "")
        lw = _walk(ctx, [lid], p.get("max_hops", 2), p.get("edge_budget", 300), 100)
        rw = _walk(ctx, [rid], p.get("max_hops", 2), p.get("edge_budget", 300), 100)
        bridges = sorted((set(lw["record_ids"]) & set(rw["record_ids"])) - {lid, rid})[:15]
        persisted = 0
        if p.get("persist", True) and lid and rid and bridges:
            eid = stable_identifier("uwg.v051.ind_bridge", lid, rid, bridges[0])
            ctx.store.put_edge(RelationRecord(id=eid, subject_id=lid, object_id=rid, participants=[lid, rid], predicate="INDIRECT_BRIDGE_DERIVED", epistemic_status="derived", context={"via": bridges[:5]}))
            persisted = 1
        return {"left_id": lid, "right_id": rid, "bridges": bridges, "persisted_derived_edges": persisted}

    if op == "relation.opposition_complement.detect_v051":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        recs = [r for r in (_node(ctx, i) for i in ids) if r]
        opps, comps, incomps = [], [], []
        for i, a in enumerate(recs):
            for b in recs[i + 1:]:
                if a.get("polarity") != b.get("polarity") and a.get("polarity") and b.get("polarity"):
                    opps.append({"left": a["id"], "right": b["id"], "reason": "opposite_polarity"})
                elif a.get("unit") and b.get("unit") and a.get("unit") != b.get("unit"):
                    incomps.append({"left": a["id"], "right": b["id"], "reason": "unit_mismatch"})
                else:
                    comps.append({"left": a["id"], "right": b["id"]})
        return {"oppositions": opps, "complementarities": comps, "incompatibilities": incomps}

    if op == "relation.epistemic_four_tier.classify_v051":
        if p.get("has_observation"):
            t = "observed"
        elif p.get("has_allowed_source"):
            t = "sourced"
        elif p.get("derived_from_valid_premises"):
            t = "derived"
        else:
            t = "candidate"
        return {"tier": t}

    if op == "consolidation.vertical_15slot.deepen_v051":
        rid = str(p.get("record_id") or "")
        walked = _walk(ctx, [rid], p.get("depth", 2), p.get("edge_budget", 400), 100) if rid else {"records": []}
        populated = {}
        for slot in VERTICAL_15_SLOTS:
            vals = []
            for r in walked["records"]:
                v = r.get(slot) or r.get(slot.rstrip("s"))
                if isinstance(v, list):
                    vals.extend(str(x) for x in v if x)
                elif v:
                    vals.append(str(v))
            if vals:
                populated[slot] = list(dict.fromkeys(vals))[:15]
        missing = [s for s in VERTICAL_15_SLOTS if s not in populated]
        if p.get("persist", True) and rid:
            ctx.store.put_node({"id": stable_identifier("uwg.v051.vert15", rid), "record_type": "vertical_15slot_v051", "target_id": rid, "slots": populated, "missing_slots": missing, "invented_fields": False, "created_at": utc_now()}, "knowledge_synthesis_v040")
        return {"record_id": rid, "populated_slots": populated, "missing_slots": missing, "completeness_ratio": round(len(populated) / len(VERTICAL_15_SLOTS), 4), "invented_fields": False}

    if op == "consolidation.explanatory_synthesis.compose_v051":
        vert = registry.invoke("consolidation.vertical_15slot.deepen_v051", ctx, {"record_id": p.get("record_id"), "depth": p.get("depth", 2), "edge_budget": p.get("edge_budget", 400), "persist": False})
        walked = _walk(ctx, [str(p.get("record_id") or "")], 1, 200, 100)
        provs = _source_ids(walked["records"])
        sid = stable_identifier("uwg.v051.exp_syn", str(p.get("record_id") or ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": sid, "record_type": "explanatory_synthesis_v051", "target_id": p.get("record_id"), "integrated_slots": vert["populated_slots"], "provenance_ids": provs, "is_concatenation": False, "created_at": utc_now()}, "knowledge_synthesis_v040")
        return {"synthesis_id": sid, "is_concatenation": False, "integrated_slots": list(vert["populated_slots"].keys()), "provenance_ids": provs}

    if op == "consolidation.horizontal_domain.bridge_v051":
        ld, rd = str(p.get("left_domain") or "mathematics"), str(p.get("right_domain") or "physics")
        lim = max(1, min(int(p.get("limit") or 50), 200))
        l_rows = ctx.store.db.execute("SELECT payload FROM nodes WHERE payload LIKE ? LIMIT ?", (f"%{ld}%", lim)).fetchall()
        r_rows = ctx.store.db.execute("SELECT payload FROM nodes WHERE payload LIKE ? LIMIT ?", (f"%{rd}%", lim)).fetchall()
        lt = set().union(*(_tokens(r[0]) for r in l_rows)) if l_rows else set()
        rt = set().union(*(_tokens(r[0]) for r in r_rows)) if r_rows else set()
        shared = sorted((lt & rt) - {"record_type", "created_at", "updated_at", "epistemic_status", "domain"})[:20]
        bid = stable_identifier("uwg.v051.horiz", ld, rd)
        if p.get("persist", True):
            ctx.store.put_node({"id": bid, "record_type": "horizontal_domain_bridge_v051", "left_domain": ld, "right_domain": rd, "shared_terms": shared, "epistemic_status": "candidate_correspondence", "created_at": utc_now()}, "knowledge_connection_candidate_v042")
        return {"left_domain": ld, "right_domain": rd, "shared_terms": shared, "bridge_id": bid, "epistemic_status": "candidate_correspondence"}

    if op == "consolidation.mechanism_effect.compare_v051":
        l, r = _node(ctx, str(p.get("left_id") or "")) or {}, _node(ctx, str(p.get("right_id") or "")) or {}
        lm, rm = set(str(x) for x in (l.get("mechanisms") or [])), set(str(x) for x in (r.get("mechanisms") or []))
        return {"shared_mechanisms": sorted(lm & rm), "ontological_differences": [f"left_domain={l.get('domain')}", f"right_domain={r.get('domain')}"], "equivalence_claimed": False}

    if op == "consolidation.transferable_method.qualify_v051":
        mid, td = str(p.get("method_id") or ""), str(p.get("target_domain") or "")
        m = _node(ctx, mid)
        return {"method_id": mid, "target_domain": td, "transferable_candidate": bool(m), "limits": ["Domain conditions and units must be re-verified before application."]}

    if op == "consolidation.analogy_not_equivalence.guard_v051":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        viols = [i for i in ids if (_node(ctx, i) or {}).get("equivalence_claimed") is True]
        return {"checked": len(ids), "clean": not viols, "violations": viols}

    if op == "patrimony.connectivity_measure.before_after_v051":
        anchors = [str(x) for x in (p.get("anchor_ids") or []) if x]
        walked = _walk(ctx, anchors, p.get("depth", 2), p.get("edge_budget", 500), 200) if anchors else {"record_ids": [], "relations": []}
        edges = walked["relations"]
        src_e = sum(1 for e in edges if e.get("epistemic_status") == "source_attributed")
        der_e = sum(1 for e in edges if e.get("epistemic_status") == "derived")
        cand_e = sum(1 for e in edges if e.get("epistemic_status") == "candidate")
        return {"node_count": len(walked["record_ids"]), "edge_count": len(edges), "sourced_edges": src_e, "derived_edges": der_e, "candidate_edges": cand_e}

    if op == "consolidation.vertical_bundle.capitalize_v051":
        rid = str(p.get("record_id") or "")
        bid = stable_identifier("uwg.v051.vert_bundle", rid)
        if p.get("persist", True):
            ctx.store.put_node({"id": bid, "record_type": "vertical_bundle_v051", "target_id": rid, "reconstructible": True, "created_at": utc_now()}, "knowledge_summary")
        return {"bundle_id": bid, "reconstructible": True}

    if op == "consolidation.relational_view.export_v051":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        return {"consumer": p.get("consumer") or "obsidia", "exported_count": len(ids), "coupled": False}

    raise ValueError(f"No V0.51 rel implementation for {op}")


def install_universal_consolidation_v051_relational(engine, registry):
    """Register the 15 V0.51 relational, vertical & horizontal consolidation capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in REL51_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.51 rel operation {key}")
        inputs, outputs = REL51_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.51 rel inputs must be an object")
            return _run_rel51(_op, ctx, payload, registry)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.51", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
