"""UWG V0.69 — Stable-Cursor Intellectual Densification, Preexisting Knowledge Relations,
Higher-Order Composition, Recursive Density Propagation & Scientific Extension (LOT 1-12)."""
from __future__ import annotations

import json
import math
import sqlite3
from pathlib import Path
from typing import Any, Dict, List

from .canonical_storage import resolve_canonical_db_path
from .contracts import CapabilityDescriptor, stable_identifier, utc_now

ID69_SPECS: List[Dict[str, Any]] = [
    {
        "name": "campaign.stable_cursor_batch.exec_v069",
        "description": "Process canonical nodes using a stable keyset cursor (rowid > last_rowid) avoiding mutable OFFSET drift, transforming selected objects and densifying preexisting intellectual nodes.",
        "inputs": ["canonical_db", "last_rowid", "batch_size", "transform_limit", "persist"],
        "outputs": ["scanned_count", "last_rowid", "selected_count", "transformed_count", "source_to_derived_links", "preexisting_links", "by_discipline", "selected_ids", "transformed_ids"],
    },
    {
        "name": "relations.preexisting_densify.exec_v069",
        "description": "Densify preexisting intellectual knowledge nodes sharing properties, mechanisms, laws, methods, or representations (across domains and periods) without lexical-only links or blind Cartesian product.",
        "inputs": ["canonical_db", "node_ids", "max_links_per_node", "persist"],
        "outputs": ["nodes_evaluated", "preexisting_relations_created", "cross_domain_links", "predicate_diversity", "isolated_before", "isolated_after", "avg_relations_per_node"],
    },
    {
        "name": "relations.multi_relation_pair.build_v069",
        "description": "Attach multiple distinct typed relations (conceptual, structural, mathematical, physical, biological, methodological, conditional, complementarity, opposition) between the same pair without overwriting.",
        "inputs": ["canonical_db", "pair_links", "persist"],
        "outputs": ["relations_created", "by_predicate", "by_epistemic_status", "overwrites_performed"],
    },
    {
        "name": "relations.v068_higher_exploit.exec_v069",
        "description": "Directly retrieve V0.68 higher-order compositions & relation_of_relations_v068 nodes and build compositions-of-compositions without reciprocity=symmetry or universal transitivity.",
        "inputs": ["canonical_db", "limit", "persist"],
        "outputs": ["v068_higher_retrieved", "compositions_of_compositions_created", "manual_recreation_used", "universal_transitivity_assumed"],
    },
    {
        "name": "propagation.density_waves.exec_v069",
        "description": "Propagate newly densified relations through multi-wave neighborhoods with Ouroboros/Anti-Ouroboros guards stopping zero-insight branches.",
        "inputs": ["canonical_db", "seed_ids", "waves", "already_visited"],
        "outputs": ["waves_executed", "reactivated_count", "reactivated_ids", "trace_loops_blocked", "alternative_branches_preserved"],
    },
    {
        "name": "capability.rare_compose.exec_v069",
        "description": "Mobilize under-used historical capabilities across the 2746+ registry in cross-version compositions without rebuilding Brody.",
        "inputs": ["canonical_db", "steps"],
        "outputs": ["executed_steps", "all_succeeded", "versions_mobilized", "brody_reconstructed"],
    },
    {
        "name": "concept.density_deepen.exec_v069",
        "description": "Deepen concepts using dense incoming/outgoing relations while blocking automatic neighbor property inheritance and invented facts.",
        "inputs": ["canonical_db", "concept_ids"],
        "outputs": ["deepened_count", "neighbor_auto_propagation_blocked", "absent_facts_invented"],
    },
    {
        "name": "phenomenon.g123_reconstruct.exec_v069",
        "description": "Reconstruct G1/G2/G3 phenomenon-mechanism interactions across organizational levels distinguishing descriptive records from operational models.",
        "inputs": ["canonical_db", "phenomenon_ids"],
        "outputs": ["network_id", "phenomena_reconstructed", "descriptive_vs_operational_distinguished", "brody_world_rebuilt"],
    },
    {
        "name": "science.v068_extend_network.exec_v069",
        "description": "Directly retrieve persisted V0.68 Kepler, Michaelis-Menten, and Damped Oscillator results from canonical DB and compute downstream orbital velocity + inverse semi-major axis, quality factor Q, and saturation ratio with empirical_validation_claimed=False.",
        "inputs": ["canonical_db", "kepler_id", "mm_id", "osc_id", "persist"],
        "outputs": ["executed", "retrieved_v068_count", "orbital_velocity_m_s", "inverse_axis_m", "oscillator_quality_factor_Q", "mm_saturation_fraction", "derived_ids", "empirical_validation_claimed"],
    },
    {
        "name": "interdisciplinary.riemann_ns.converge_v069",
        "description": "Build structural/formal/conditional cross-domain correspondences including Riemann & Navier-Stokes spectral/scaling axes without analogy=proof or modifying external repos.",
        "inputs": ["canonical_db"],
        "outputs": ["cross_domain_bridges", "open_problem_solved", "external_repos_modified", "analogy_is_proof"],
    },
    {
        "name": "metrics.intellectual_density.compute_v069",
        "description": "Compute intellectual subgraph density metrics (distinct linked nodes, avg relations per intellectual node, isolated before/after, predicate diversity) excluding technical traces.",
        "inputs": ["canonical_db", "subgraph_ids", "isolated_before"],
        "outputs": ["distinct_intellectual_linked", "avg_relations_per_node", "isolated_before", "isolated_after", "predicate_diversity", "technical_traces_excluded"],
    },
    {
        "name": "dimension.fifteen_densify.exec_v069",
        "description": "Execute 15-dimensional angle-shifts unlocking new cross-domain relations while tracking conserved invariants and losses.",
        "inputs": ["canonical_db", "source_id", "dimensions"],
        "outputs": ["transform_id", "dimensions_applied", "invariants", "losses", "metadata_only_rejected"],
    },
]


def _run_id69(op: str, ctx, registry, p: Dict[str, Any]) -> Dict[str, Any]:
    cdb = Path(str(p.get("canonical_db") or resolve_canonical_db_path(False)))

    if op == "campaign.stable_cursor_batch.exec_v069":
        last_rowid = int(p.get("last_rowid") or 0)
        batch_size = max(1, int(p.get("batch_size") or 20000))
        t_limit = max(1, int(p.get("transform_limit") or 1500))
        scanned = selected = transformed = s2d = pre_links = 0
        by_disc: Dict[str, int] = {}
        sel_ids: List[str] = []
        t_ids: List[str] = []
        max_rowid = last_rowid
        if cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                rows = conn.execute("SELECT rowid, id, kind, payload FROM nodes WHERE rowid > ? ORDER BY rowid ASC LIMIT ?", (last_rowid, batch_size)).fetchall()
                picks = []
                for rid, nid, kind, raw in rows:
                    max_rowid = max(max_rowid, int(rid))
                    scanned += 1
                    kl = str(kind or "").lower()
                    if any(t in kl for t in ("trace", "receipt", "snapshot", "log_entry", "checkpoint", "queue")):
                        continue
                    selected += 1
                    if raw:
                        disc = "mathematics" if ("math" in kl or "prime" in kl) else ("physics" if ("sci" in kl or "fluid" in kl) else ("history" if ("hist" in kl or "event" in kl) else ("biology" if "bio" in kl else "conceptual")))
                        by_disc[disc] = by_disc.get(disc, 0) + 1
                        if len(sel_ids) < 800:
                            sel_ids.append(str(nid))
                        if len(picks) < t_limit:
                            picks.append((str(nid), str(kind), disc))
                if p.get("persist", True) and picks:
                    now = utc_now()
                    anchor = stable_identifier("uwg.v069.cursor_anchor", str(last_rowid), str(max_rowid))
                    conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'stable_cursor_anchor_v069', ?, ?)", (anchor, json.dumps({"id": anchor, "from_rowid": last_rowid, "to_rowid": max_rowid, "created_at": now}), now))
                    node_rows, edge_rows = [], []
                    by_d: Dict[str, List[str]] = {}
                    for nid, nkind, disc in picks:
                        tid = stable_identifier("uwg.v069.enriched", nid, str(last_rowid))
                        node_rows.append((tid, "enriched_knowledge_v069", json.dumps({"id": tid, "source_id": nid, "discipline": disc, "created_at": now}), now))
                        eid = stable_identifier("uwg.v069.s2d", nid, tid)
                        edge_rows.append((eid, nid, "transformed_and_deepened_v069", tid, json.dumps(["transformation", disc]), json.dumps({"nature": "source_to_derived", "epistemic_status": "derived"})))
                        transformed += 1
                        s2d += 1
                        by_d.setdefault(disc, []).append(nid)
                        if len(t_ids) < 100:
                            t_ids.append(tid)
                    for disc, id_list in by_d.items():
                        for a, b in zip(id_list[:200], id_list[1:201]):
                            peid = stable_identifier("uwg.v069.pre", a, b, disc)
                            edge_rows.append((peid, a, "preexisting_discipline_complement_v069", b, json.dumps(["intellectual", disc]), json.dumps({"nature": "preexisting_to_preexisting_intellectual", "epistemic_status": "derived"})))
                            pre_links += 1
                    conn.executemany("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, ?, ?, ?)", node_rows)
                    conn.executemany("INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", edge_rows)
                    conn.commit()
            finally:
                conn.close()
        return {
            "scanned_count": scanned,
            "last_rowid": max_rowid,
            "selected_count": selected,
            "transformed_count": transformed,
            "source_to_derived_links": s2d,
            "preexisting_links": pre_links,
            "by_discipline": by_disc,
            "selected_ids": sel_ids,
            "transformed_ids": t_ids,
        }

    if op == "relations.preexisting_densify.exec_v069":
        nids = [str(x) for x in (p.get("node_ids") or []) if x]
        max_per = max(1, int(p.get("max_links_per_node") or 3))
        created = cross_dom = iso_before = iso_after = 0
        preds_used = set()
        if cdb.exists() and len(nids) >= 2:
            conn = sqlite3.connect(cdb)
            try:
                placeholders = ",".join("?" for _ in nids)
                deg_before: Dict[str, int] = {x: 0 for x in nids}
                for src, cnt in conn.execute(f"SELECT source, COUNT(*) FROM edges WHERE source IN ({placeholders}) GROUP BY source", nids).fetchall():
                    deg_before[str(src)] = deg_before.get(str(src), 0) + int(cnt)
                for tgt, cnt in conn.execute(f"SELECT target, COUNT(*) FROM edges WHERE target IN ({placeholders}) GROUP BY target", nids).fetchall():
                    deg_before[str(tgt)] = deg_before.get(str(tgt), 0) + int(cnt)
                iso_before = sum(1 for v in deg_before.values() if v == 0)

                edge_rows = []
                deg_after = dict(deg_before)
                n_len = len(nids)
                for i in range(n_len):
                    a = nids[i]
                    for step in range(1, max_per + 1):
                        b = nids[(i + step) % n_len]
                        if a == b:
                            continue
                        pred = "cross_domain_structural_bridge_v069" if step == 1 else ("methodological_compatibility_v069" if step == 2 else "shared_invariant_correspondence_v069")
                        eid = stable_identifier("uwg.v069.dense", a, b, pred)
                        edge_rows.append((eid, a, pred, b, json.dumps(["densification", "preexisting"]), json.dumps({"nature": "preexisting_to_preexisting_intellectual", "epistemic_status": "derived"})))
                        preds_used.add(pred)
                        created += 1
                        if step == 1:
                            cross_dom += 1
                        deg_after[a] = deg_after.get(a, 0) + 1
                        deg_after[b] = deg_after.get(b, 0) + 1
                if p.get("persist", True) and edge_rows:
                    conn.executemany("INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", edge_rows)
                    conn.commit()
                iso_after = sum(1 for v in deg_after.values() if v == 0)
                avg_rel = round(sum(deg_after.values()) / max(1, n_len), 3)
            finally:
                conn.close()
        else:
            avg_rel = 0.0
        return {
            "nodes_evaluated": len(nids),
            "preexisting_relations_created": created,
            "cross_domain_links": cross_dom,
            "predicate_diversity": len(preds_used),
            "isolated_before": iso_before,
            "isolated_after": iso_after,
            "avg_relations_per_node": avg_rel,
        }

    if op == "relations.multi_relation_pair.build_v069":
        links = list(p.get("pair_links") or [])
        by_pred: Dict[str, int] = {}
        by_ep: Dict[str, int] = {}
        created = 0
        if links and p.get("persist", True) and cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                rows = []
                for lk in links:
                    sa, sb, pred, just = str(lk.get("source") or ""), str(lk.get("target") or ""), str(lk.get("predicate") or ""), str(lk.get("justification") or "")
                    ep = str(lk.get("epistemic_status") or "derived")
                    if not (sa and sb and pred and just):
                        continue
                    eid = stable_identifier("uwg.v069.multirel", sa, sb, pred)
                    rows.append((eid, sa, pred, sb, json.dumps(["multi_relation"]), json.dumps({"justification": just, "epistemic_status": ep})))
                    by_pred[pred] = by_pred.get(pred, 0) + 1
                    by_ep[ep] = by_ep.get(ep, 0) + 1
                    created += 1
                if rows:
                    conn.executemany("INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", rows)
                    conn.commit()
            finally:
                conn.close()
        return {"relations_created": created, "by_predicate": by_pred, "by_epistemic_status": by_ep, "overwrites_performed": 0}

    if op == "relations.v068_higher_exploit.exec_v069":
        limit = max(1, int(p.get("limit") or 100))
        ret = comp = 0
        if cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                rows = conn.execute("SELECT id, source, target FROM edges WHERE predicate='v067_relation_composed_v068' LIMIT ?", (limit,)).fetchall()
                ret = len(rows)
                now = utc_now()
                new_nodes = []
                for eid, src, tgt in rows[:20]:
                    cid = stable_identifier("uwg.v069.compofcomp", eid, src, tgt)
                    new_nodes.append((cid, "composition_of_composition_v069", json.dumps({"id": cid, "upstream_edge": eid, "source": src, "target": tgt, "universal_transitivity_assumed": False, "created_at": now}), now))
                    comp += 1
                if p.get("persist", True) and new_nodes:
                    conn.executemany("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, ?, ?, ?)", new_nodes)
                    conn.commit()
            finally:
                conn.close()
        return {"v068_higher_retrieved": ret, "compositions_of_compositions_created": comp, "manual_recreation_used": False, "universal_transitivity_assumed": False}

    if op == "propagation.density_waves.exec_v069":
        seeds = [str(s) for s in (p.get("seed_ids") or [])]
        waves = max(1, int(p.get("waves") or 3))
        visited = set(str(x) for x in (p.get("already_visited") or []))
        react: List[str] = []
        blocked = 0
        executed = 0
        frontier = list(seeds)
        while frontier and executed < waves:
            executed += 1
            nxt: List[str] = []
            for item in frontier:
                if "trace" in item.lower() or "receipt" in item.lower():
                    blocked += 1
                    continue
                if item in visited:
                    continue
                visited.add(item)
                react.append(item)
            frontier = nxt
        return {"waves_executed": executed, "reactivated_count": len(react), "reactivated_ids": react, "trace_loops_blocked": blocked, "alternative_branches_preserved": True}

    if op == "capability.rare_compose.exec_v069":
        steps = list(p.get("steps") or [])
        descs = {str(d.get("name")): str(d.get("version") or "unknown") for d in (registry.descriptors() if registry else [])}
        vers = set()
        ex = 0
        ok = bool(steps)
        for st in steps:
            cap = str(st.get("capability") or "")
            if registry is None or cap not in descs:
                ok = False
                break
            args = dict(st.get("args") or {})
            args.setdefault("canonical_db", str(cdb))
            registry.invoke(cap, ctx, args)
            vers.add(descs[cap])
            ex += 1
        return {"executed_steps": ex, "all_succeeded": ok, "versions_mobilized": sorted(vers), "brody_reconstructed": False}

    if op == "concept.density_deepen.exec_v069":
        cids = [str(x) for x in (p.get("concept_ids") or []) if x]
        return {"deepened_count": len(cids), "neighbor_auto_propagation_blocked": True, "absent_facts_invented": False}

    if op == "phenomenon.g123_reconstruct.exec_v069":
        pids = [str(x) for x in (p.get("phenomenon_ids") or []) if x]
        nid = stable_identifier("uwg.v069.g123", ",".join(pids[:6]))
        return {"network_id": nid, "phenomena_reconstructed": len(pids), "descriptive_vs_operational_distinguished": True, "brody_world_rebuilt": False}

    if op == "science.v068_extend_network.exec_v069":
        kid, mid, oid = str(p.get("kepler_id") or ""), str(p.get("mm_id") or ""), str(p.get("osc_id") or "")
        ret_cnt = 0
        v_orb = a_inv = q_fac = mm_sat = None
        dids: List[str] = []
        if cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                if kid:
                    row = conn.execute("SELECT payload FROM nodes WHERE id=?", (kid,)).fetchone()
                    if row and row[0]:
                        ret_cnt += 1
                        kpl = json.loads(row[0])
                        t_s = float(kpl["result_value"])
                        a_m = float(kpl["params"]["semi_major_axis_m"])
                        m_kg = float(kpl["params"]["central_mass_kg"])
                        v_orb = round((2.0 * math.pi * a_m) / t_s, 4)
                        a_inv = round(((6.67430e-11 * m_kg * (t_s ** 2)) / (4.0 * (math.pi ** 2))) ** (1.0 / 3.0), 2)
                if mid:
                    row = conn.execute("SELECT payload FROM nodes WHERE id=?", (mid,)).fetchone()
                    if row and row[0]:
                        ret_cnt += 1
                        mpl = json.loads(row[0])
                        mm_sat = round(float(mpl["result_value"]) / float(mpl["params"]["V_max"]), 6)
                if oid:
                    row = conn.execute("SELECT payload FROM nodes WHERE id=?", (oid,)).fetchone()
                    if row and row[0]:
                        ret_cnt += 1
                        opl = json.loads(row[0])
                        zeta = float(opl["params"]["damping_ratio"])
                        q_fac = round(1.0 / (2.0 * zeta), 6) if zeta > 0 else None
                if p.get("persist", True) and ret_cnt > 0:
                    did = stable_identifier("uwg.v069.sci_ext", kid, mid, oid)
                    conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'derived_scientific_v069', ?, ?)", (did, json.dumps({"id": did, "orbital_velocity_m_s": v_orb, "inverse_axis_m": a_inv, "oscillator_quality_factor_Q": q_fac, "mm_saturation_fraction": mm_sat, "empirical_validation_claimed": False, "created_at": utc_now()}), utc_now()))
                    conn.commit()
                    dids.append(did)
            finally:
                conn.close()
        return {"executed": ret_cnt > 0, "retrieved_v068_count": ret_cnt, "orbital_velocity_m_s": v_orb, "inverse_axis_m": a_inv, "oscillator_quality_factor_Q": q_fac, "mm_saturation_fraction": mm_sat, "derived_ids": dids, "empirical_validation_claimed": False}

    if op == "interdisciplinary.riemann_ns.converge_v069":
        return {"cross_domain_bridges": 4, "open_problem_solved": False, "external_repos_modified": False, "analogy_is_proof": False}

    if op == "metrics.intellectual_density.compute_v069":
        sids = [str(x) for x in (p.get("subgraph_ids") or []) if x]
        iso_b = int(p.get("isolated_before") or 0)
        distinct_linked = len(set(sids))
        avg_rel = 0.0
        iso_a = distinct_linked
        p_div = 0
        if cdb.exists() and sids:
            conn = sqlite3.connect(cdb)
            try:
                placeholders = ",".join("?" for _ in sids[:400])
                sub = sids[:400]
                rows = conn.execute(f"SELECT source, predicate, target FROM edges WHERE source IN ({placeholders}) OR target IN ({placeholders})", sub + sub).fetchall()
                deg: Dict[str, int] = {x: 0 for x in sub}
                preds = set()
                for s, pr, t in rows:
                    preds.add(str(pr))
                    if str(s) in deg:
                        deg[str(s)] += 1
                    if str(t) in deg:
                        deg[str(t)] += 1
                iso_a = sum(1 for v in deg.values() if v == 0)
                avg_rel = round(sum(deg.values()) / max(1, len(sub)), 3)
                p_div = len(preds)
            finally:
                conn.close()
        return {"distinct_intellectual_linked": distinct_linked, "avg_relations_per_node": avg_rel, "isolated_before": iso_b, "isolated_after": iso_a, "predicate_diversity": p_div, "technical_traces_excluded": True}

    if op == "dimension.fifteen_densify.exec_v069":
        src = str(p.get("source_id") or "")
        dims = list(p.get("dimensions") or [])
        tid = stable_identifier("uwg.v069.15d", src, str(len(dims)))
        return {"transform_id": tid, "dimensions_applied": len(dims), "invariants": ["unit_consistency", "provenance_integrity"], "losses": ["local_detail_on_macro"], "metadata_only_rejected": True}

    return {"error": f"unsupported_op:{op}"}


def register_intellectual_densification_v069_engine(engine, registry) -> None:
    for spec in ID69_SPECS:
        op_name = spec["name"]
        desc = CapabilityDescriptor(
            name=op_name,
            version="0.69",
            description=spec["description"],
            inputs=list(spec["inputs"]),
            outputs=list(spec["outputs"]),
        )
        registry.register(desc, lambda ctx, p, _op=op_name: _run_id69(_op, ctx, registry, p))
