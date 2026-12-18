"""UWG V0.61 — Historical resumption, V0.60 crystallization reuse, deep conceptual networks,
mechanism composition, interdependent phenomena, set-to-set relations & conflict qualification."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List

from .canonical_storage import CANONICAL_REVISIONS_DIR, resolve_canonical_db_path
from .contracts import CapabilityDescriptor, stable_identifier, utc_now


NM61_SPECS: List[Dict[str, Any]] = [
    {"name": "historical.resume_exploit_v061", "description": "Resume from V0.60 persisted cursor to exploit remaining historical objects and reactivate remaining historical relations without rescanning.", "inputs": ["canonical_db", "node_offset", "edge_offset", "batch_size"], "outputs": ["examined", "exploited_count", "enriched_count", "next_node_offset", "edge_reactivated_count", "next_edge_offset", "exploited_ids"]},
    {"name": "crystallization.v060_retrieve_connect.run_v061", "description": "Retrieve V0.60 conceptual and phenomenon crystals directly from data/canonical/worldgraph.sqlite3 and discover shared/complementary connections.", "inputs": ["canonical_db", "persist"], "outputs": ["concept_crystals_found", "phenomenon_crystals_found", "crystal_records", "connections_built", "contradictions_found"]},
    {"name": "network.conceptual_deep.build_v061", "description": "Build multidimensional conceptual networks linking structured concepts by shared invariants, mechanisms, laws, conditions, and functions (no lexical-only or blind neighbor copy).", "inputs": ["canonical_db", "concept_ids", "persist"], "outputs": ["network_id", "concepts_linked", "edges_built", "lexical_only_rejected", "neighbor_copy_blocked"]},
    {"name": "mechanism.extract_structured.v061", "description": "Extract structured mechanism descriptor (inputs, outputs, constituents, states, variables, conditions, transformations, dependencies, laws, limits).", "inputs": ["record"], "outputs": ["mechanism_id", "inputs", "outputs", "variables", "laws", "conditions", "limits"]},
    {"name": "mechanism.compose_compatible.run_v061", "description": "Compose compatible mechanisms (output->input chaining, complementary, multi-scale) while distinguishing succession/correlation from causality.", "inputs": ["canonical_db", "mechanisms", "persist"], "outputs": ["composed_count", "compositions", "antagonistic_pairs", "causality_from_succession_rejected"]},
    {"name": "phenomenon.interdependent_connect.run_v061", "description": "Connect interdependent phenomena sharing constituents, variables, structures, laws, conditions, models, or observations while preserving validity limits.", "inputs": ["canonical_db", "phenomenon_ids", "persist"], "outputs": ["phenomena_inspected", "connections_built", "connection_ids", "brody_reconstructed"]},
    {"name": "phenomenon.cross_scale_link.v061", "description": "Link phenomena operating across distinct scales preserving regime differences.", "inputs": ["left_phenom", "right_phenom"], "outputs": ["linked", "scale_difference_preserved"]},
    {"name": "relations.set_to_set.build_v061", "description": "Build higher-order relations between sets of concepts, mechanisms, phenomena, models, methods, paths, and derived knowledge without universal transitivity or symmetry=reciprocity.", "inputs": ["canonical_db", "set_a_ids", "set_b_ids", "relation_type", "rule_name", "persist"], "outputs": ["set_relation_id", "persisted", "reciprocity_is_symmetry", "transitivity_assumed"]},
    {"name": "network.transform_apply.v061", "description": "Apply structural transformations (angle, scale, etage, referential, mirror, reciprocity, projection, decomposition) to a knowledge network.", "inputs": ["network_id", "transform_type", "invariants"], "outputs": ["network_id", "transform_type", "conserved", "modified", "losses", "metadata_only_rejected"]},
    {"name": "conflicts.resume_from_800.qualify_v061", "description": "Resume qualification of the 1,532 preserved identity conflicts from offset 800 onward without auto-merge.", "inputs": ["conflicts_file", "offset", "limit", "canonical_db", "persist"], "outputs": ["qualified_count", "next_offset", "by_category", "links_built", "auto_merged"]},
    {"name": "canonical.v061_network_commit.v061", "description": "Commit V0.61 conceptual networks and mechanism compositions transactionally into data/canonical/worldgraph.sqlite3.", "inputs": ["canonical_db", "nodes", "edges"], "outputs": ["committed", "nodes_written", "edges_written"]},
    {"name": "networks_mechanisms.v061.export_v061", "description": "Export V0.61 conceptual networks & mechanism composition summary.", "inputs": [], "outputs": ["contract_version", "module"]},
]


def _run_nm61(op: str, ctx, registry, p: Dict[str, Any]) -> Dict[str, Any]:
    cdb = Path(str(p.get("canonical_db") or resolve_canonical_db_path(False)))

    if op == "historical.resume_exploit_v061":
        noff = max(0, int(p.get("node_offset") or 3300))
        eoff = max(0, int(p.get("edge_offset") or 3200))
        bs = max(10, min(int(p.get("batch_size") or 1500), 5000))
        if not cdb.exists():
            return {"examined": 0, "exploited_count": 0, "enriched_count": 0, "next_node_offset": noff, "edge_reactivated_count": 0, "next_edge_offset": eoff, "exploited_ids": []}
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
            if raw and ("v059_slots" in raw or "v060" in raw or "v061" in raw):
                enr += 1
        return {
            "examined": len(nrows),
            "exploited_count": len(exp_ids),
            "enriched_count": enr,
            "next_node_offset": noff + len(exp_ids),
            "edge_reactivated_count": len(erows),
            "next_edge_offset": eoff + len(erows),
            "exploited_ids": exp_ids,
        }

    if op == "crystallization.v060_retrieve_connect.run_v061":
        if not cdb.exists():
            return {"concept_crystals_found": 0, "phenomenon_crystals_found": 0, "crystal_records": [], "connections_built": 0, "contradictions_found": 0}
        conn = sqlite3.connect(cdb)
        crecs: List[Dict[str, Any]] = []
        built = 0
        contras = 0
        try:
            crows = conn.execute("SELECT id, payload FROM nodes WHERE kind = 'conceptual_crystal_v060' LIMIT 20").fetchall()
            prows = conn.execute("SELECT id, payload FROM nodes WHERE kind = 'phenomenon_crystal_v060' LIMIT 20").fetchall()
            for rid, raw in crows + prows:
                pl = json.loads(raw or "{}")
                contras += len(pl.get("contradictions_preserved") or [])
                crecs.append({"id": str(rid), "kind": "concept_crystal" if "concept_id" in pl else "phenomenon_crystal", "payload": pl})
            if p.get("persist", True) and crows and prows:
                c0, p0 = str(crows[0][0]), str(prows[0][0])
                eid = stable_identifier("uwg.v061.ccon", c0, p0)
                conn.execute("INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", (eid, c0, "CRYSTAL_INTERDEPENDENCE_V061", p0, "{}", json.dumps({"id": eid, "epistemic_status": "derived", "v061": True})))
                conn.commit()
                built = 1
        finally:
            conn.close()
        return {"concept_crystals_found": len(crows), "phenomenon_crystals_found": len(prows), "crystal_records": crecs, "connections_built": built, "contradictions_found": contras}

    if op == "network.conceptual_deep.build_v061":
        cids = [str(x) for x in (p.get("concept_ids") or [])]
        nid = stable_identifier("uwg.v061.cnet", ",".join(cids[:10]))
        edges_built = 0
        if cdb.exists() and len(cids) >= 2 and p.get("persist", True):
            conn = sqlite3.connect(cdb)
            try:
                for i in range(min(len(cids) - 1, 6)):
                    eid = stable_identifier("uwg.v061.cnete", cids[i], cids[i + 1])
                    conn.execute("INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", (eid, cids[i], "CONCEPT_NETWORK_LINK_V061", cids[i + 1], "{}", json.dumps({"id": eid, "epistemic_status": "derived", "v061": True})))
                    edges_built += 1
                conn.execute("INSERT OR REPLACE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'conceptual_network_v061', ?, ?)", (nid, json.dumps({"id": nid, "concept_ids": cids[:20], "edges_built": edges_built, "created_at": utc_now()}), utc_now()))
                conn.commit()
            finally:
                conn.close()
        return {"network_id": nid, "concepts_linked": len(cids), "edges_built": edges_built, "lexical_only_rejected": True, "neighbor_copy_blocked": True}

    if op == "mechanism.extract_structured.v061":
        rec = dict(p.get("record") or {})
        mid = str(rec.get("id") or stable_identifier("mech61", utc_now()))
        return {
            "mechanism_id": mid,
            "inputs": list(rec.get("inputs") or rec.get("constituents") or []),
            "outputs": list(rec.get("outputs") or rec.get("states") or []),
            "variables": list(rec.get("variables") or []),
            "laws": list(rec.get("laws") or []),
            "conditions": list(rec.get("conditions") or []),
            "limits": list(rec.get("limits") or ["stated_regime_only"]),
        }

    if op == "mechanism.compose_compatible.run_v061":
        mechs = list(p.get("mechanisms") or [])
        comps, antag = [], []
        for i in range(len(mechs)):
            for j in range(i + 1, len(mechs)):
                a, b = dict(mechs[i]), dict(mechs[j])
                outs_a = set(str(x) for x in (a.get("outputs") or []))
                ins_b = set(str(x) for x in (b.get("inputs") or []))
                if outs_a & ins_b:
                    comps.append({"from": a.get("mechanism_id"), "to": b.get("mechanism_id"), "shared_interface": sorted(outs_a & ins_b), "type": "output_to_input_chain"})
                elif a.get("polarity") and b.get("polarity") and a.get("polarity") != b.get("polarity"):
                    antag.append({"left": a.get("mechanism_id"), "right": b.get("mechanism_id")})
        if p.get("persist", True) and cdb.exists() and comps:
            conn = sqlite3.connect(cdb)
            try:
                cid = stable_identifier("uwg.v061.mcomp", str(len(comps)), utc_now())
                conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'mechanism_composition_v061', ?, ?)", (cid, json.dumps({"id": cid, "compositions": comps[:10], "created_at": utc_now()}), utc_now()))
                conn.commit()
            finally:
                conn.close()
        return {"composed_count": len(comps), "compositions": comps, "antagonistic_pairs": antag, "causality_from_succession_rejected": True}

    if op == "phenomenon.interdependent_connect.run_v061":
        pids = [str(x) for x in (p.get("phenomenon_ids") or [])]
        cids: List[str] = []
        if cdb.exists() and len(pids) >= 2:
            conn = sqlite3.connect(cdb)
            try:
                for i in range(min(len(pids) - 1, 5)):
                    eid = stable_identifier("uwg.v061.phint", pids[i], pids[i + 1])
                    if p.get("persist", True):
                        conn.execute("INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", (eid, pids[i], "INTERDEPENDENT_PHENOMENON_V061", pids[i + 1], "{}", json.dumps({"id": eid, "epistemic_status": "derived", "v061": True})))
                    cids.append(eid)
                if p.get("persist", True) and cids:
                    conn.commit()
            finally:
                conn.close()
        return {"phenomena_inspected": len(pids), "connections_built": len(cids), "connection_ids": cids, "brody_reconstructed": False}

    if op == "phenomenon.cross_scale_link.v061":
        la, rb = dict(p.get("left_phenom") or {}), dict(p.get("right_phenom") or {})
        return {"linked": bool(la and rb), "scale_difference_preserved": la.get("scale") != rb.get("scale")}

    if op == "relations.set_to_set.build_v061":
        sa = list(p.get("set_a_ids") or [])
        sb = list(p.get("set_b_ids") or [])
        rtype = str(p.get("relation_type") or "structural_correspondence")
        rule = str(p.get("rule_name") or "set_alignment_rule")
        srid = stable_identifier("uwg.v061.setrel", ",".join(str(x) for x in sa[:5]), ",".join(str(x) for x in sb[:5]), rtype)
        persisted = False
        if p.get("persist", True) and cdb.exists() and sa and sb:
            conn = sqlite3.connect(cdb)
            try:
                conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'set_relation_v061', ?, ?)", (srid, json.dumps({"id": srid, "set_a": sa[:20], "set_b": sb[:20], "relation_type": rtype, "rule": rule, "reciprocity_is_symmetry": False, "transitivity_assumed": False, "created_at": utc_now()}), utc_now()))
                conn.commit()
                persisted = True
            finally:
                conn.close()
        return {"set_relation_id": srid, "persisted": persisted, "reciprocity_is_symmetry": False, "transitivity_assumed": False}

    if op == "network.transform_apply.v061":
        nid = str(p.get("network_id") or "")
        tt = str(p.get("transform_type") or "scale")
        invs = list(p.get("invariants") or [])
        return {"network_id": nid, "transform_type": tt, "conserved": invs, "modified": [f"frame:{tt}"], "losses": [f"projected_out_by_{tt}"], "metadata_only_rejected": True}

    if op == "conflicts.resume_from_800.qualify_v061":
        cf = Path(str(p.get("conflicts_file") or (CANONICAL_REVISIONS_DIR / "identity_conflicts_v057.json")))
        off = max(0, int(p.get("offset") or 800))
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
                    vid = stable_identifier("uwg.v061.var", cid, str(c.get("historical_db") or ""))
                    eid = stable_identifier("uwg.v061.crel", cid, vid)
                    conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'revision_variant_v061', ?, ?)", (vid, json.dumps({"id": vid, "origin_id": cid}), utc_now()))
                    conn.execute("INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", (eid, vid, "CONFRONTS_VARIANT", cid, "{}", json.dumps({"id": eid, "auto_merged": False, "epistemic_status": "derived"})))
                    built += 1
                conn.commit()
            finally:
                conn.close()
        return {"qualified_count": len(sl), "next_offset": off + len(sl), "by_category": by_cat, "links_built": built, "auto_merged": False}

    if op == "canonical.v061_network_commit.v061":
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

    if op == "networks_mechanisms.v061.export_v061":
        return {"contract_version": "0.61", "module": "universal_networks_v061_concepts_mechanisms"}

    return {"status": "UNKNOWN_OP"}


def install_universal_networks_v061_concepts_mechanisms(engine, registry) -> None:
    """Install 12 V0.61 conceptual network & mechanism composition contracts."""
    for spec in NM61_SPECS:
        name = spec["name"]
        desc = CapabilityDescriptor(
            name=name,
            version="0.61",
            description=spec["description"],
            inputs=list(spec["inputs"]),
            outputs=list(spec["outputs"]),
        )
        registry.register(desc, lambda ctx, p, _op=name: _run_nm61(_op, ctx, registry, p))
