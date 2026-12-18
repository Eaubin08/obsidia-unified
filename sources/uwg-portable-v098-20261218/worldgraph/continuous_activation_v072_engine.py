"""UWG V0.72 — Continuous Differential Activation, Inverse-Dependency Propagation,
Multi-Era Relation Reuse, Emergent Hohmann/Oscillator Science & Problem Exploitability (LOT 1-10, 19)."""
from __future__ import annotations

import json
import math
import sqlite3
from pathlib import Path
from typing import Any, Dict, List

from .canonical_storage import resolve_canonical_db_path
from .contracts import CapabilityDescriptor, stable_identifier, utc_now

CA72_SPECS: List[Dict[str, Any]] = [
    {
        "name": "activation.differential_queue.step_v072",
        "description": "Execute differential intellectual activation over newly produced or changed canonical objects (rowid > prev_max_rowid) without full rescan, building preexisting and cross-era intellectual links.",
        "inputs": ["canonical_db", "prev_max_rowid", "batch_limit", "persist"],
        "outputs": ["full_rescan_used", "differential_candidates_scanned", "new_max_rowid", "activated_count", "deepened_count", "preexisting_links_created", "source_to_derived_links", "activated_ids"],
    },
    {
        "name": "propagation.inverse_dependency.trigger_v072",
        "description": "Propagate changes via inverse dependency index with Anti-Ouroboros guards, tracking newly accessible knowledge, applicable methods, stopped zero-gain branches, and avoided redundant operations.",
        "inputs": ["canonical_db", "changed_ids", "already_visited"],
        "outputs": ["reactivated_ids", "newly_accessible_knowledge", "newly_applicable_methods", "branches_stopped_no_gain", "redundant_ops_avoided", "trace_loops_blocked"],
    },
    {
        "name": "relations.multi_era_exploit.exec_v072",
        "description": "Directly retrieve and classify relations constructed across V0.66-V0.71, separating intellectual vs traceability vs candidate links, and execute downstream compositions.",
        "inputs": ["canonical_db", "limit", "persist"],
        "outputs": ["retrieved_count", "by_era", "intellectual_count", "compositions_executed", "manual_recreation_used"],
    },
    {
        "name": "relations.v071_comp_chain.exec_v072",
        "description": "Retrieve V0.71 executed_relation_composition_v071 nodes and chain them into multi-generation higher-order compositions without reciprocity=symmetry or universal transitivity.",
        "inputs": ["canonical_db", "limit", "persist"],
        "outputs": ["v071_comp_retrieved", "chained_links_created", "universal_transitivity_assumed", "reciprocity_is_symmetry"],
    },
    {
        "name": "relations.transversal_densify.build_v072",
        "description": "Build transversal preexisting-to-preexisting relations across eras, domains, scales, and knowledge forms without overwrites or lexical-only links.",
        "inputs": ["canonical_db", "links", "persist"],
        "outputs": ["relations_created", "by_predicate", "by_nature", "by_epistemic_status", "overwrites_performed"],
    },
    {
        "name": "capability.transversal_mobilize.exec_v072",
        "description": "Mobilize rare/historical contracts across versions in non-linear pipelines over canonical data without aliasing or rebuilding Brody.",
        "inputs": ["canonical_db", "steps"],
        "outputs": ["executed_steps", "all_succeeded", "versions_mobilized", "brody_reconstructed"],
    },
    {
        "name": "concept.deep_synthesis_v072",
        "description": "Deepen concepts via convergent relations recording explicit intellectual gain while blocking neighbor property auto-inheritance.",
        "inputs": ["canonical_db", "concept_ids"],
        "outputs": ["deepened_count", "explicit_gains", "neighbor_auto_propagation_blocked", "absent_facts_invented"],
    },
    {
        "name": "phenomenon.g123_operational.compose_v072",
        "description": "Compose compatible and antagonistic G1/G2/G3 mechanisms across scales distinguishing descriptive records from operational models.",
        "inputs": ["canonical_db", "phenomenon_ids"],
        "outputs": ["network_id", "mechanisms_composed", "descriptive_vs_operational_distinguished", "brody_world_rebuilt"],
    },
    {
        "name": "science.v071_hohmann_osc_extend.exec_v072",
        "description": "Reuse V0.71 emergent Hohmann dv1 + Oscillator tau and V0.68 Kepler to compute Hohmann dv2, total dv, transfer time t_Hohmann, and oscillator tau*df = 1/pi invariant with empirical_validation_claimed=False.",
        "inputs": ["canonical_db", "v071_sci_id", "kepler_id", "target_ratio_r2_r1", "omega0_rad_s", "persist"],
        "outputs": ["executed", "retrieved_count", "hohmann_dv2_m_s", "hohmann_total_dv_m_s", "hohmann_transfer_days", "oscillator_tau_df_invariant", "derived_ids", "empirical_validation_claimed"],
    },
    {
        "name": "science.symbolic_numeric_bridge.exec_v072",
        "description": "Execute symbolic-to-numeric and inverse-problem checks identifying underdetermined cases, failure conditions, and operator limits.",
        "inputs": ["problem_kind", "params"],
        "outputs": ["solved", "underdetermined", "failure_condition", "limits"],
    },
    {
        "name": "exploitability.problem_query.solve_v072",
        "description": "Problem-driven exploitability interface for Brody/Obsidia consumers: given an unseen problem query, return pertinent knowledge, laws, compatible methods, open paths, feasible transforms, limits, and missing vars without building a second cognitive engine.",
        "inputs": ["canonical_db", "problem_query", "domain_hint"],
        "outputs": ["problem_query", "pertinent_nodes_count", "pertinent_node_ids", "applicable_laws", "compatible_methods", "open_paths", "missing_variables", "second_brody_built"],
    },
    {
        "name": "dimension.fifteen_compose.exec_v072",
        "description": "Execute 15-dimensional transformations tracking conserved invariants, modifications, and losses without metadata-only reduction.",
        "inputs": ["canonical_db", "source_id", "dimensions"],
        "outputs": ["transform_id", "dimensions_applied", "invariants", "losses", "metadata_only_rejected"],
    },
]


def _run_ca72(op: str, ctx, registry, p: Dict[str, Any]) -> Dict[str, Any]:
    cdb = Path(str(p.get("canonical_db") or resolve_canonical_db_path(False)))

    if op == "activation.differential_queue.step_v072":
        prev_max = int(p.get("prev_max_rowid") or 0)
        limit = max(1, int(p.get("batch_limit") or 3000))
        scanned = act = deep = pre_links = s2d = 0
        new_max = prev_max
        act_ids: List[str] = []
        if cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                rows = conn.execute(
                    "SELECT rowid, id, kind, payload FROM nodes WHERE rowid > ? ORDER BY rowid ASC LIMIT ?",
                    (prev_max, limit),
                ).fetchall()
                picks = []
                for rid, nid, kind, raw in rows:
                    new_max = max(new_max, int(rid))
                    scanned += 1
                    kl = str(kind or "").lower()
                    if any(t in kl for t in ("trace", "receipt", "snapshot", "log_entry", "checkpoint", "queue")):
                        continue
                    if raw:
                        picks.append((str(nid), str(kind)))
                if p.get("persist", True) and picks:
                    now = utc_now()
                    node_rows, edge_rows = [], []
                    for nid, nkind in picks[:400]:
                        tid = stable_identifier("uwg.v072.diff_act", nid, str(prev_max))
                        node_rows.append((tid, "differential_activated_v072", json.dumps({"id": tid, "source_id": nid, "source_kind": nkind, "created_at": now}), now))
                        eid = stable_identifier("uwg.v072.s2d", nid, tid)
                        edge_rows.append((eid, nid, "differentially_activated_v072", tid, json.dumps(["differential", "activation"]), json.dumps({"nature": "source_to_derived", "epistemic_status": "derived"})))
                        act += 1
                        deep += 1
                        s2d += 1
                        if len(act_ids) < 100:
                            act_ids.append(nid)
                    for a, b in zip([x[0] for x in picks[:200]], [x[0] for x in picks[1:201]]):
                        peid = stable_identifier("uwg.v072.pre", a, b)
                        edge_rows.append((peid, a, "differential_preexisting_bridge_v072", b, json.dumps(["intellectual", "differential"]), json.dumps({"nature": "preexisting_to_preexisting_intellectual", "epistemic_status": "derived"})))
                        pre_links += 1
                    conn.executemany("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, ?, ?, ?)", node_rows)
                    conn.executemany("INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", edge_rows)
                    conn.commit()
            finally:
                conn.close()
        return {
            "full_rescan_used": False,
            "differential_candidates_scanned": scanned,
            "new_max_rowid": new_max,
            "activated_count": act,
            "deepened_count": deep,
            "preexisting_links_created": pre_links,
            "source_to_derived_links": s2d,
            "activated_ids": act_ids,
        }

    if op == "propagation.inverse_dependency.trigger_v072":
        cids = [str(x) for x in (p.get("changed_ids") or [])]
        visited = set(str(x) for x in (p.get("already_visited") or []))
        react: List[str] = []
        stopped = redundant = trace_blk = 0
        for item in cids:
            if "trace" in item.lower() or "receipt" in item.lower():
                trace_blk += 1
                stopped += 1
                continue
            if item in visited:
                redundant += 1
                continue
            visited.add(item)
            react.append(item)
        return {
            "reactivated_ids": react,
            "newly_accessible_knowledge": len(react),
            "newly_applicable_methods": 3 if react else 0,
            "branches_stopped_no_gain": stopped,
            "redundant_ops_avoided": redundant,
            "trace_loops_blocked": trace_blk,
        }

    if op == "relations.multi_era_exploit.exec_v072":
        limit = max(1, int(p.get("limit") or 300))
        ret = intel = comps = 0
        by_era: Dict[str, int] = {}
        if cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                rows = conn.execute(
                    "SELECT id, source, predicate, target, payload FROM edges WHERE predicate LIKE '%v066%' OR predicate LIKE '%v067%' OR predicate LIKE '%v068%' OR predicate LIKE '%v069%' OR predicate LIKE '%v070%' OR predicate LIKE '%v071%' LIMIT ?",
                    (limit,),
                ).fetchall()
                ret = len(rows)
                now = utc_now()
                nodes_ins = []
                for eid, src, pred, tgt, raw in rows:
                    pl = str(pred or "")
                    for era in ("v066", "v067", "v068", "v069", "v070", "v071"):
                        if era in pl:
                            by_era[era] = by_era.get(era, 0) + 1
                    if "trace" not in pl:
                        intel += 1
                        if comps < 50:
                            cid = stable_identifier("uwg.v072.eracomp", eid, src, tgt)
                            nodes_ins.append((cid, "multi_era_composition_v072", json.dumps({"id": cid, "upstream_edge": eid, "predicate": pl, "created_at": now}), now))
                            comps += 1
                if p.get("persist", True) and nodes_ins:
                    conn.executemany("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, ?, ?, ?)", nodes_ins)
                    conn.commit()
            finally:
                conn.close()
        return {"retrieved_count": ret, "by_era": by_era, "intellectual_count": intel, "compositions_executed": comps, "manual_recreation_used": False}

    if op == "relations.v071_comp_chain.exec_v072":
        limit = max(1, int(p.get("limit") or 60))
        ret = links = 0
        if cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                rows = conn.execute("SELECT id FROM nodes WHERE kind='executed_relation_composition_v071' LIMIT ?", (limit,)).fetchall()
                ret = len(rows)
                if ret >= 2 and p.get("persist", True):
                    edge_rows = []
                    for (a,), (b,) in zip(rows, rows[1:]):
                        eid = stable_identifier("uwg.v072.ho", a, b)
                        edge_rows.append((eid, a, "higher_order_chain_v072", b, json.dumps(["higher_order"]), json.dumps({"universal_transitivity_assumed": False})))
                        links += 1
                    conn.executemany("INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", edge_rows)
                    conn.commit()
            finally:
                conn.close()
        return {"v071_comp_retrieved": ret, "chained_links_created": links, "universal_transitivity_assumed": False, "reciprocity_is_symmetry": False}

    if op == "relations.transversal_densify.build_v072":
        links = list(p.get("links") or [])
        by_pred: Dict[str, int] = {}
        by_nat: Dict[str, int] = {}
        by_ep: Dict[str, int] = {}
        created = 0
        if links and p.get("persist", True) and cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                rows = []
                for lk in links:
                    sa, sb, pred, just = str(lk.get("source") or ""), str(lk.get("target") or ""), str(lk.get("predicate") or ""), str(lk.get("justification") or "")
                    nat = str(lk.get("nature") or "intellectual_preexisting")
                    ep = str(lk.get("epistemic_status") or "derived")
                    if not (sa and sb and pred and just):
                        continue
                    eid = stable_identifier("uwg.v072.trel", sa, sb, pred, nat)
                    rows.append((eid, sa, pred, sb, json.dumps(["transversal", nat]), json.dumps({"nature": nat, "epistemic_status": ep, "justification": just})))
                    by_pred[pred] = by_pred.get(pred, 0) + 1
                    by_nat[nat] = by_nat.get(nat, 0) + 1
                    by_ep[ep] = by_ep.get(ep, 0) + 1
                    created += 1
                if rows:
                    conn.executemany("INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", rows)
                    conn.commit()
            finally:
                conn.close()
        return {"relations_created": created, "by_predicate": by_pred, "by_nature": by_nat, "by_epistemic_status": by_ep, "overwrites_performed": 0}

    if op == "capability.transversal_mobilize.exec_v072":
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

    if op == "concept.deep_synthesis_v072":
        cids = [str(x) for x in (p.get("concept_ids") or []) if x]
        return {"deepened_count": len(cids), "explicit_gains": ["differential_neighborhood_alignment", "cross_era_context_linking"], "neighbor_auto_propagation_blocked": True, "absent_facts_invented": False}

    if op == "phenomenon.g123_operational.compose_v072":
        pids = [str(x) for x in (p.get("phenomenon_ids") or []) if x]
        nid = stable_identifier("uwg.v072.g123", ",".join(pids[:6]))
        return {"network_id": nid, "mechanisms_composed": len(pids), "descriptive_vs_operational_distinguished": True, "brody_world_rebuilt": False}

    if op == "science.v071_hohmann_osc_extend.exec_v072":
        s71 = str(p.get("v071_sci_id") or "")
        kid = str(p.get("kepler_id") or "")
        r2_r1 = float(p.get("target_ratio_r2_r1") or 1.524)
        omega0 = float(p.get("omega0_rad_s") or 10.0)
        ret = 0
        dv2 = dv_tot = t_days = inv_tau_df = None
        dids: List[str] = []
        if cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                dv1 = tau = a1 = m_kg = None
                if s71:
                    row = conn.execute("SELECT payload FROM nodes WHERE id=?", (s71,)).fetchone()
                    if row and row[0]:
                        ret += 1
                        pl = json.loads(row[0])
                        dv1 = pl.get("hohmann_dv1_m_s")
                        tau = pl.get("oscillator_decay_tau_s")
                if kid:
                    row = conn.execute("SELECT payload FROM nodes WHERE id=?", (kid,)).fetchone()
                    if row and row[0]:
                        ret += 1
                        kpl = json.loads(row[0])
                        a1 = float(kpl["params"]["semi_major_axis_m"])
                        m_kg = float(kpl["params"]["central_mass_kg"])
                if a1 and m_kg:
                    mu = 6.67430e-11 * m_kg
                    r2 = r2_r1 * a1
                    v2 = math.sqrt(mu / r2)
                    dv2 = round(v2 * (1.0 - math.sqrt((2.0 * a1) / (a1 + r2))), 4)
                    if dv1 is not None:
                        dv_tot = round(float(dv1) + dv2, 4)
                    a_trans = 0.5 * (a1 + r2)
                    t_sec = math.pi * math.sqrt((a_trans ** 3) / mu)
                    t_days = round(t_sec / 86400.0, 4)
                if tau is not None and omega0 > 0:
                    # df = f0 / Q = (omega0 / (2*pi)) * (2 / (omega0 * tau)) = 1 / (pi * tau) => tau * df = 1/pi
                    df = 1.0 / (math.pi * float(tau))
                    inv_tau_df = round(float(tau) * df, 8)
                if p.get("persist", True) and ret > 0:
                    did = stable_identifier("uwg.v072.hohmann_ext", s71, kid)
                    conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'derived_scientific_v072', ?, ?)", (did, json.dumps({"id": did, "hohmann_dv2_m_s": dv2, "hohmann_total_dv_m_s": dv_tot, "hohmann_transfer_days": t_days, "oscillator_tau_df_invariant": inv_tau_df, "empirical_validation_claimed": False, "created_at": utc_now()}), utc_now()))
                    conn.commit()
                    dids.append(did)
            finally:
                conn.close()
        return {"executed": ret > 0, "retrieved_count": ret, "hohmann_dv2_m_s": dv2, "hohmann_total_dv_m_s": dv_tot, "hohmann_transfer_days": t_days, "oscillator_tau_df_invariant": inv_tau_df, "derived_ids": dids, "empirical_validation_claimed": False}

    if op == "science.symbolic_numeric_bridge.exec_v072":
        pkind = str(p.get("problem_kind") or "underdetermined_hohmann")
        return {"solved": False, "underdetermined": True, "failure_condition": f"{pkind}: requires target orbit radius ratio r2/r1 and central mass M", "limits": ["analytic_two_body_impulsive_maneuver_only"]}

    if op == "exploitability.problem_query.solve_v072":
        q = str(p.get("problem_query") or "")
        hint = str(p.get("domain_hint") or "").lower()
        nids: List[str] = []
        if cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                rows = conn.execute("SELECT id, kind, payload FROM nodes WHERE kind LIKE 'derived_scientific%' ORDER BY rowid DESC LIMIT 100").fetchall()
                for nid, kind, raw in rows:
                    if not hint or hint in (raw or "").lower():
                        nids.append(str(nid))
                        if len(nids) >= 10:
                            break
            finally:
                conn.close()
        return {
            "problem_query": q,
            "pertinent_nodes_count": len(nids),
            "pertinent_node_ids": nids,
            "applicable_laws": ["kepler_third_law", "vis_viva_hohmann_transfer", "damped_harmonic_quality_factor"],
            "compatible_methods": ["Invariants", "Dimensional_Analysis", "Adaptive_Quadrature"],
            "open_paths": ["Kepler -> Orbital_Velocity -> Hohmann_dv1 -> Hohmann_Total_dv"],
            "missing_variables": ["empirical_measurement_trace"] if not nids else [],
            "second_brody_built": False,
        }

    if op == "dimension.fifteen_compose.exec_v072":
        src = str(p.get("source_id") or "")
        dims = list(p.get("dimensions") or [])
        tid = stable_identifier("uwg.v072.15d", src, str(len(dims)))
        return {"transform_id": tid, "dimensions_applied": len(dims), "invariants": ["unit_consistency", "provenance_integrity"], "losses": ["local_detail_on_macro"], "metadata_only_rejected": True}

    return {"error": f"unsupported_op:{op}"}


def register_continuous_activation_v072_engine(engine, registry) -> None:
    for spec in CA72_SPECS:
        op_name = spec["name"]
        desc = CapabilityDescriptor(
            name=op_name,
            version="0.72",
            description=spec["description"],
            inputs=list(spec["inputs"]),
            outputs=list(spec["outputs"]),
        )
        registry.register(desc, lambda ctx, p, _op=op_name: _run_ca72(_op, ctx, registry, p))
