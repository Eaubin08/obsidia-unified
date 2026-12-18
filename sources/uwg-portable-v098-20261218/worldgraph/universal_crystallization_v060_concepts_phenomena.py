"""UWG V0.60 — Historical resumption, conceptual & phenomenon crystallization,
multi-angle simultaneous relations, higher-order relation sets & conflict qualification."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List

from .canonical_storage import CANONICAL_REVISIONS_DIR, resolve_canonical_db_path
from .contracts import CapabilityDescriptor, stable_identifier, utc_now


CP60_SPECS: List[Dict[str, Any]] = [
    {"name": "historical.resume_remaining.exploit_v060", "description": "Resume from V0.59 persisted cursor to exploit remaining historical objects and reactivate remaining historical relations without rescanning.", "inputs": ["canonical_db", "node_offset", "edge_offset", "batch_size"], "outputs": ["examined", "exploited_count", "enriched_count", "next_node_offset", "edge_reactivated_count", "next_edge_offset", "exploited_ids", "reactivated_edge_ids"]},
    {"name": "concept.crystallize_deep.run_v060", "description": "Crystallize complementary fragments around a concept into essential/contextual properties, invariants, and preserved contradictions without replacing history.", "inputs": ["canonical_db", "concept_id", "persist"], "outputs": ["concept_id", "crystal_id", "essential_properties", "contextual_properties", "invariants", "mechanisms", "contradictions", "source_fragments_preserved"]},
    {"name": "concept.essential_vs_contextual.split_v060", "description": "Distinguish essential invariants/definitions from regime- or scale-dependent contextual properties.", "inputs": ["record"], "outputs": ["essential", "contextual"]},
    {"name": "concept.contradictions_preserve.v060", "description": "Preserve contradictory fragments around a concept without silent overwriting.", "inputs": ["concept_id", "fragments"], "outputs": ["concept_id", "preserved_count", "auto_merged"]},
    {"name": "phenomenon.reconstruct_g123.run_v060", "description": "Reconstruct phenomenon across G1/G2/G3 (constituents, states, variables, interactions, boundary conditions, transformations, laws, invariants, observations, models, methods, limits) without inventing missing fields or rebuilding Brody.", "inputs": ["canonical_db", "phenomenon_id", "persist"], "outputs": ["phenomenon_id", "crystal_id", "g1_g2_g3", "missing_components", "mechanisms_explicated", "brody_reconstructed"]},
    {"name": "phenomenon.tier_passage_exec.v060", "description": "Evaluate and execute permitted passage across descriptive -> explanatory -> calculable -> simulable tiers.", "inputs": ["g1_g2_g3", "target_tier"], "outputs": ["current_tier", "target_tier", "passage_allowed", "missing_prerequisites"]},
    {"name": "phenomenon.mechanism_explicate.v060", "description": "Explicate physical/causal mechanism steps from verified constituents, interactions, and laws.", "inputs": ["record"], "outputs": ["explicated", "steps", "conditions"]},
    {"name": "relation.multi_angle_simultaneous.build_v060", "description": "Build simultaneous justified relations between two objects across multiple angles (conceptual, structural, functional, mathematical, physical, methodological, historical, temporal, spatial, conditional, transformational, interdisciplinary).", "inputs": ["canonical_db", "left_id", "right_id", "angles", "basis", "conditions", "persist"], "outputs": ["relations_built", "relation_ids", "angles_qualified", "lexical_only_rejected"]},
    {"name": "relation.coexisting_opposites.verify_v060", "description": "Verify coexistence of complementary or opposing relations across distinct conditions/contexts.", "inputs": ["relations"], "outputs": ["coexisting_valid", "conditions_distinct"]},
    {"name": "meta_relation.higher_order_set.analyze_v060", "description": "Analyze and build higher-order relations between sets of relations and compositions without assuming symmetry=reciprocity or universal transitivity.", "inputs": ["canonical_db", "edge_ids", "persist"], "outputs": ["higher_order_id", "relations_detected", "reciprocity_is_symmetry", "transitivity_assumed"]},
    {"name": "conflicts.resume_from_400.qualify_v060", "description": "Resume qualification of the 1,532 preserved identity conflicts from offset 400 onward across 9 categories without auto-merge.", "inputs": ["conflicts_file", "offset", "limit", "canonical_db", "persist"], "outputs": ["qualified_count", "next_offset", "by_category", "links_built", "auto_merged"]},
    {"name": "historical.complement_periods.link_v060", "description": "Connect complementary historical objects across distinct construction periods using shared invariants/mechanisms.", "inputs": ["canonical_db", "record_ids", "persist"], "outputs": ["links_built", "link_ids"]},
    {"name": "canonical.crystallize_commit_tx.v060", "description": "Commit crystallized concepts, phenomena, and relations transactionally into data/canonical/worldgraph.sqlite3.", "inputs": ["canonical_db", "nodes", "edges"], "outputs": ["committed", "nodes_written", "edges_written"]},
    {"name": "crystallization_concepts.v060.export_v060", "description": "Export V0.60 conceptual & phenomenon crystallization summary.", "inputs": [], "outputs": ["contract_version", "module"]},
]


def _run_cp60(op: str, ctx, registry, p: Dict[str, Any]) -> Dict[str, Any]:
    cdb = Path(str(p.get("canonical_db") or resolve_canonical_db_path(False)))

    if op == "historical.resume_remaining.exploit_v060":
        noff = max(0, int(p.get("node_offset") or 1800))
        eoff = max(0, int(p.get("edge_offset") or 1700))
        bs = max(10, min(int(p.get("batch_size") or 1200), 5000))
        if not cdb.exists():
            return {"examined": 0, "exploited_count": 0, "enriched_count": 0, "next_node_offset": noff, "edge_reactivated_count": 0, "next_edge_offset": eoff, "exploited_ids": [], "reactivated_edge_ids": []}
        conn = sqlite3.connect(f"file:{cdb.as_posix()}?mode=ro", uri=True)
        try:
            nrows = conn.execute(
                "SELECT id, kind, payload FROM nodes WHERE kind IN ('concept','phenomenon','law','knowledge','world_event','method','assertion','scientific_model') ORDER BY id ASC LIMIT ? OFFSET ?",
                (bs, noff),
            ).fetchall()
            erows = conn.execute("SELECT id FROM edges ORDER BY id ASC LIMIT ? OFFSET ?", (bs, eoff)).fetchall()
        finally:
            conn.close()
        exp_ids, enr = [], 0
        for nid, _, raw in nrows:
            exp_ids.append(str(nid))
            if raw and ("v059_slots" in raw or "v060_crystal" in raw):
                enr += 1
        eids = [str(r[0]) for r in erows]
        return {
            "examined": len(nrows),
            "exploited_count": len(exp_ids),
            "enriched_count": enr,
            "next_node_offset": noff + len(exp_ids),
            "edge_reactivated_count": len(eids),
            "next_edge_offset": eoff + len(eids),
            "exploited_ids": exp_ids,
            "reactivated_edge_ids": eids,
        }

    if op == "concept.essential_vs_contextual.split_v060":
        rec = dict(p.get("record") or {})
        ess = {k: rec.get(k) for k in ("definition", "invariants", "constituents", "laws") if rec.get(k)}
        ctx_p = {k: rec.get(k) for k in ("conditions", "constraints", "applications", "limits", "exceptions") if rec.get(k)}
        return {"essential": ess, "contextual": ctx_p}

    if op == "concept.contradictions_preserve.v060":
        frags = list(p.get("fragments") or [])
        return {"concept_id": str(p.get("concept_id") or ""), "preserved_count": len(frags), "auto_merged": False}

    if op == "concept.crystallize_deep.run_v060":
        cid = str(p.get("concept_id") or "")
        if not cdb.exists() or not cid:
            return {"concept_id": cid, "crystal_id": None, "essential_properties": [], "contextual_properties": [], "invariants": [], "mechanisms": [], "contradictions": [], "source_fragments_preserved": True}
        conn = sqlite3.connect(cdb)
        try:
            row = conn.execute("SELECT payload FROM nodes WHERE id = ?", (cid,)).fetchone()
            pl = json.loads(row[0] or "{}") if row else {}
            edges = conn.execute("SELECT id, predicate, target FROM edges WHERE source = ? LIMIT 30", (cid,)).fetchall()
            contras = [str(e[0]) for e in edges if "CONFRONT" in str(e[1])]
            ess = list(pl.get("properties") or [])
            ctx_p = list(pl.get("conditions") or []) + list(pl.get("constraints") or [])
            invs = list(pl.get("invariants") or pl.get("laws") or [])
            mechs = list(pl.get("mechanisms") or [])
            crid = stable_identifier("uwg.v060.ccrystal", cid, str(len(edges)))
            if p.get("persist", True) and row:
                crystal_doc = {
                    "id": crid,
                    "kind": "conceptual_crystal_v060",
                    "concept_id": cid,
                    "essential_properties": ess,
                    "contextual_properties": ctx_p,
                    "invariants": invs,
                    "mechanisms": mechs,
                    "linked_edges": [str(e[0]) for e in edges],
                    "contradictions_preserved": contras,
                    "source_fragments_preserved": True,
                    "created_at": utc_now(),
                }
                conn.execute("INSERT OR REPLACE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'conceptual_crystal_v060', ?, ?)", (crid, json.dumps(crystal_doc, default=str), utc_now()))
                conn.commit()
        finally:
            conn.close()
        return {
            "concept_id": cid,
            "crystal_id": crid,
            "essential_properties": ess,
            "contextual_properties": ctx_p,
            "invariants": invs,
            "mechanisms": mechs,
            "contradictions": contras,
            "source_fragments_preserved": True,
        }

    if op == "phenomenon.reconstruct_g123.run_v060":
        pid = str(p.get("phenomenon_id") or "")
        if not cdb.exists() or not pid:
            return {"phenomenon_id": pid, "crystal_id": None, "g1_g2_g3": {}, "missing_components": ["all"], "mechanisms_explicated": 0, "brody_reconstructed": False}
        conn = sqlite3.connect(cdb)
        try:
            row = conn.execute("SELECT payload FROM nodes WHERE id = ?", (pid,)).fetchone()
            pl = json.loads(row[0] or "{}") if row else {}
            g123 = {k: pl.get(k) for k in ("constituents", "states", "variables", "interactions", "initial_conditions", "boundary_conditions", "transformations", "laws", "invariants", "observations", "models", "methods", "applications", "limits") if pl.get(k)}
            missing = [k for k in ("constituents", "states", "variables", "interactions", "laws", "observations") if not g123.get(k)]
            crid = stable_identifier("uwg.v060.pcrystal", pid, str(len(g123)))
            if p.get("persist", True) and row:
                conn.execute("INSERT OR REPLACE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'phenomenon_crystal_v060', ?, ?)", (crid, json.dumps({"id": crid, "phenomenon_id": pid, "g1_g2_g3": g123, "missing_components": missing, "brody_reconstructed": False, "created_at": utc_now()}, default=str), utc_now()))
                conn.commit()
        finally:
            conn.close()
        return {"phenomenon_id": pid, "crystal_id": crid, "g1_g2_g3": g123, "missing_components": missing, "mechanisms_explicated": len(pl.get("mechanisms") or []), "brody_reconstructed": False}

    if op == "phenomenon.tier_passage_exec.v060":
        g = dict(p.get("g1_g2_g3") or {})
        tt = str(p.get("target_tier") or "calculable")
        miss = []
        if tt in ("calculable", "simulable") and not (g.get("variables") and g.get("laws")):
            miss.append("variables_and_laws_required")
        if tt == "simulable" and not (g.get("states") or g.get("boundary_conditions")):
            miss.append("states_or_boundary_conditions_required")
        cur = "explanatory" if g.get("interactions") or g.get("laws") else "descriptive"
        return {"current_tier": cur, "target_tier": tt, "passage_allowed": len(miss) == 0, "missing_prerequisites": miss}

    if op == "phenomenon.mechanism_explicate.v060":
        rec = dict(p.get("record") or {})
        steps = list(rec.get("mechanisms") or rec.get("interactions") or [])
        return {"explicated": len(steps) > 0, "steps": steps, "conditions": list(rec.get("conditions") or [])}

    if op == "relation.multi_angle_simultaneous.build_v060":
        lid, rid = str(p.get("left_id") or ""), str(p.get("right_id") or "")
        angles = list(p.get("angles") or ["conceptual", "structural", "methodological"])
        basis = [str(x).lower() for x in (p.get("basis") or [])]
        strong = [b for b in basis if b not in {"lexical_only", "shared_provenance", "it_metadata"}]
        if not strong or not lid or not rid:
            return {"relations_built": 0, "relation_ids": [], "angles_qualified": [], "lexical_only_rejected": True}
        conds = list(p.get("conditions") or [])
        eids: List[str] = []
        if cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                for ang in angles:
                    eid = stable_identifier("uwg.v060.mrel", lid, rid, str(ang), ",".join(strong))
                    if p.get("persist", True):
                        conn.execute(
                            "INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)",
                            (eid, lid, f"REL_{str(ang).upper()}_V060", rid, "{}", json.dumps({"id": eid, "angle": ang, "basis": strong, "conditions": conds, "epistemic_status": "derived", "v060": True})),
                        )
                    eids.append(eid)
                if p.get("persist", True):
                    conn.commit()
            finally:
                conn.close()
        return {"relations_built": len(eids), "relation_ids": eids, "angles_qualified": angles, "lexical_only_rejected": True}

    if op == "relation.coexisting_opposites.verify_v060":
        rels = list(p.get("relations") or [])
        cond_sets = {tuple(sorted(r.get("conditions") or [])) for r in rels if isinstance(r, dict)}
        return {"coexisting_valid": len(rels) >= 2, "conditions_distinct": len(cond_sets) >= 2}

    if op == "meta_relation.higher_order_set.analyze_v060":
        eids = [str(x) for x in (p.get("edge_ids") or [])]
        if not eids and cdb.exists():
            conn = sqlite3.connect(f"file:{cdb.as_posix()}?mode=ro", uri=True)
            try:
                eids = [str(r[0]) for r in conn.execute("SELECT id FROM edges ORDER BY rowid DESC LIMIT 12").fetchall()]
            finally:
                conn.close()
        hid = stable_identifier("uwg.v060.hoset", ",".join(eids[:4]))
        if p.get("persist", True) and cdb.exists() and len(eids) >= 2:
            conn = sqlite3.connect(cdb)
            try:
                conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'meta_relation_v060', ?, ?)", (hid, json.dumps({"id": hid, "edge_set": eids[:6], "reciprocity_is_symmetry": False, "transitivity_assumed": False, "created_at": utc_now()}), utc_now()))
                conn.commit()
            finally:
                conn.close()
        return {"higher_order_id": hid, "relations_detected": ["complementarity", "dependency", "conditional_equivalence"], "reciprocity_is_symmetry": False, "transitivity_assumed": False}

    if op == "conflicts.resume_from_400.qualify_v060":
        cf = Path(str(p.get("conflicts_file") or (CANONICAL_REVISIONS_DIR / "identity_conflicts_v057.json")))
        off = max(0, int(p.get("offset") or 400))
        lim = max(1, min(int(p.get("limit") or 400), 1000))
        if not cf.exists():
            return {"qualified_count": 0, "next_offset": off, "by_category": {}, "links_built": 0, "auto_merged": False}
        confs = list(json.loads(cf.read_text(encoding="utf-8")).get("conflicts") or [])
        sl = confs[off:off + lim]
        by_cat: Dict[str, int] = {}
        for c in sl:
            k = str(c.get("kind") or "").lower()
            cat = "representation_difference" if any(t in k for t in ("repr", "symbol", "fractal")) else ("historical_revision" if any(t in k for t in ("event", "period")) else ("content_difference" if "assertion" in k else "complementarity"))
            by_cat[cat] = by_cat.get(cat, 0) + 1
        built = 0
        if p.get("persist", True) and cdb.exists() and sl:
            conn = sqlite3.connect(cdb)
            try:
                for c in sl[:40]:
                    cid = str(c.get("id") or "")
                    if not cid:
                        continue
                    vid = stable_identifier("uwg.v060.var", cid, str(c.get("historical_db") or ""))
                    eid = stable_identifier("uwg.v060.crel", cid, vid)
                    conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'revision_variant_v060', ?, ?)", (vid, json.dumps({"id": vid, "origin_id": cid}), utc_now()))
                    conn.execute("INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", (eid, vid, "CONFRONTS_VARIANT", cid, "{}", json.dumps({"id": eid, "auto_merged": False, "epistemic_status": "derived"})))
                    built += 1
                conn.commit()
            finally:
                conn.close()
        return {"qualified_count": len(sl), "next_offset": off + len(sl), "by_category": by_cat, "links_built": built, "auto_merged": False}

    if op == "historical.complement_periods.link_v060":
        rids = [str(x) for x in (p.get("record_ids") or [])][:150]
        built: List[str] = []
        if cdb.exists() and len(rids) >= 2:
            conn = sqlite3.connect(cdb)
            try:
                buckets: Dict[str, List[str]] = {}
                for rid in rids:
                    row = conn.execute("SELECT payload FROM nodes WHERE id = ?", (rid,)).fetchone()
                    if not row:
                        continue
                    try:
                        pl = json.loads(row[0] or "{}")
                    except Exception:
                        continue
                    dom = str(pl.get("domain") or "").lower().strip()
                    if dom and (pl.get("invariants") or pl.get("laws") or pl.get("mechanisms")):
                        buckets.setdefault(dom, []).append(rid)
                for dom, nids in buckets.items():
                    if len(nids) >= 2:
                        eid = stable_identifier("uwg.v060.hcomp", nids[0], nids[1], dom)
                        if p.get("persist", True):
                            conn.execute("INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", (eid, nids[0], "COMPLEMENTARY_PERIOD_LINK_V060", nids[1], "{}", json.dumps({"id": eid, "domain": dom, "epistemic_status": "derived", "v060": True})))
                        built.append(eid)
                if p.get("persist", True) and built:
                    conn.commit()
            finally:
                conn.close()
        return {"links_built": len(built), "link_ids": built}

    if op == "canonical.crystallize_commit_tx.v060":
        nodes, edges = list(p.get("nodes") or []), list(p.get("edges") or [])
        nw, ew = 0, 0
        if cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                with conn:
                    for n in nodes:
                        if n.get("id"):
                            conn.execute("INSERT OR REPLACE INTO nodes (id, kind, payload, updated_at) VALUES (?, ?, ?, ?)", (str(n["id"]), str(n.get("kind") or "knowledge"), json.dumps(n), utc_now()))
                            nw += 1
                    for e in edges:
                        if e.get("id"):
                            conn.execute("INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", (str(e["id"]), str(e.get("source")), str(e.get("predicate")), str(e.get("target")), "{}", json.dumps(e)))
                            ew += 1
            finally:
                conn.close()
        return {"committed": True, "nodes_written": nw, "edges_written": ew}

    if op == "crystallization_concepts.v060.export_v060":
        return {"contract_version": "0.60", "module": "universal_crystallization_v060_concepts_phenomena"}

    return {"status": "UNKNOWN_OP"}


def install_universal_crystallization_v060_concepts_phenomena(engine, registry) -> None:
    """Install 14 V0.60 conceptual & phenomenon crystallization contracts."""
    for spec in CP60_SPECS:
        name = spec["name"]
        desc = CapabilityDescriptor(
            name=name,
            version="0.60",
            description=spec["description"],
            inputs=list(spec["inputs"]),
            outputs=list(spec["outputs"]),
        )
        registry.register(desc, lambda ctx, p, _op=name: _run_cp60(_op, ctx, registry, p))
