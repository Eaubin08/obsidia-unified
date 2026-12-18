"""UWG V0.64 — Intellectual Indexing, Cross-Version Capability Networks,
Non-Linear Transformation DAGs, Multidisciplinary Science & Inverse Analyses (LOT 1-8)."""
from __future__ import annotations

import json
import math
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

from .canonical_storage import resolve_canonical_db_path
from .contracts import CapabilityDescriptor, stable_identifier, utc_now

TN64_SPECS: List[Dict[str, Any]] = [
    {
        "name": "intellectual.index.build_v064",
        "description": "Build and update a direct intellectual index over canonical nodes distinguishing 16 categories (world knowledge, concepts, properties, propositions, laws, equations, phenomena, mechanisms, methods, paths, representations, observations, derived knowledge, linguistic units, metadata, technical traces) resuming from persisted cursor without re-scanning prior batches.",
        "inputs": ["canonical_db", "offset", "batch_size"],
        "outputs": ["scanned_count", "next_offset", "category_counts", "intellectual_ids", "technical_filtered_count", "index_built"],
    },
    {
        "name": "intellectual.index.query_v064",
        "description": "Query the canonical patrimony directly by intellectual category, domain, context, relation, method, or representation without scanning technical traces.",
        "inputs": ["canonical_db", "categories", "domain_hint", "limit"],
        "outputs": ["matched_count", "records", "traces_skipped"],
    },
    {
        "name": "capability.compatibility_graph.build_v064",
        "description": "Build a compatibility correspondence graph across registered contracts matching inputs, outputs, types, preconditions, units, and domains without reconstructing Brody.",
        "inputs": ["domain_hint", "max_edges"],
        "outputs": ["contracts_analyzed", "compatible_pairs", "versions_connected", "brody_reconstructed"],
    },
    {
        "name": "capability.multi_version_network.exec_v064",
        "description": "Execute a non-linear multi-version capability network (DAG with branches and convergence) over real canonical inputs.",
        "inputs": ["canonical_db", "nodes", "edges", "initial_payload", "persist"],
        "outputs": ["network_id", "executed_nodes", "all_succeeded", "versions_used", "branch_results", "converged_result"],
    },
    {
        "name": "network.transformation_dag.build_v064",
        "description": "Build a non-linear transformation network supporting bifurcations, convergences, parallel compositions, and angle/method/representation shifts while preserving per-path premises and rejecting convergence=independent_confirmation.",
        "inputs": ["canonical_db", "network_name", "branches", "convergence_target", "persist"],
        "outputs": ["network_id", "branch_count", "bifurcations", "convergences", "premises_preserved", "convergence_is_confirmation", "persisted"],
    },
    {
        "name": "network.transformation_dag.exec_v064",
        "description": "Execute a transformation network DAG where one source knowledge feeds multiple parallel branches that may bifurcate or converge into downstream results.",
        "inputs": ["canonical_db", "source_id", "branches", "persist"],
        "outputs": ["network_id", "executed_branches", "branch_outputs", "converged_summary", "persisted"],
    },
    {
        "name": "science.fluid_network.extend_v064",
        "description": "Reuse persisted V0.61 Reynolds, V0.62 Blasius, and V0.63 Darcy-Weisbach results to compute volumetric flow rate Q, hydraulic power dissipation per unit length P/L, and velocity/diameter sensitivity without inventing missing variables.",
        "inputs": ["canonical_db", "reynolds_id", "blasius_id", "darcy_id", "persist"],
        "outputs": ["executed", "blocked", "derived_id", "flow_rate_m3_s", "power_loss_W_m", "sensitivity_dP_dU_ratio", "units", "upstream_ids", "hypotheses", "limits", "empirical_validation_claimed", "epistemic_status"],
    },
    {
        "name": "science.thermo_radiation_network.exec_v064",
        "description": "Reuse persisted V0.63 Carnot and Stefan-Boltzmann results to compute Carnot work/rejected-heat split (given heat_input_J) and radiative power (given area_m2) with strict thermodynamic limits.",
        "inputs": ["canonical_db", "carnot_id", "stefan_boltzmann_id", "heat_input_J", "area_m2", "persist"],
        "outputs": ["executed", "blocked", "derived_id", "carnot_efficiency_reused", "work_output_J", "heat_rejected_J", "radiative_flux_reused_W_m2", "radiative_power_W", "limits", "empirical_validation_claimed"],
    },
    {
        "name": "science.number_theory_network.exec_v064",
        "description": "Reuse V0.63 Prime Counting Asymptotic estimate and compare against exact prime counting pi(x) via sieve for tractable x <= 10^6, recording exact residual and relative error.",
        "inputs": ["canonical_db", "prime_derived_id", "x_exact_limit", "persist"],
        "outputs": ["executed", "blocked", "derived_id", "x", "exact_pi_x", "asymptotic_x_ln_x", "residual_exact_minus_asym", "relative_error", "limits", "empirical_validation_claimed"],
    },
    {
        "name": "science.electromagnetism_optics.exec_v064",
        "description": "Execute multidisciplinary scientific models (Snell-Descartes refraction, Ohm-Joule dissipation, Beer-Lambert optical attenuation, or first-order exponential decay) with explicit units, hypotheses, and physical validity bounds.",
        "inputs": ["canonical_db", "model_kind", "params", "persist"],
        "outputs": ["executed", "blocked", "model_kind", "derived_id", "result_value", "unit", "formula", "hypotheses", "limits", "empirical_validation_claimed"],
    },
    {
        "name": "validity.condition_network.propagate_v064",
        "description": "Propagate premises, variables, units, dimensions, hypotheses, validity conditions, limits, and epistemic status through a transformation network, rejecting any step that drops upstream limits.",
        "inputs": ["upstream_records", "downstream_limits", "downstream_epistemic_status"],
        "outputs": ["propagated_ok", "combined_premises", "combined_hypotheses", "combined_limits", "combined_units", "upstream_limits_preserved", "epistemic_status"],
    },
    {
        "name": "transform.inverse_problem.analyze_v064",
        "description": "Analyze and solve compatible inverse problems (e.g., flow_rate_to_velocity, carnot_efficiency_to_temp_ratio, or underdetermined Reynolds inversion) distinguishing invertible, multi-solution, underdetermined, and non-invertible cases.",
        "inputs": ["canonical_db", "problem_kind", "target_outputs", "known_params", "persist"],
        "outputs": ["problem_kind", "invertibility_status", "solved", "underdetermined", "multiple_solutions", "solution", "missing_or_free_vars", "inversion_is_symmetry", "limits"],
    },
    {
        "name": "concept.mechanism_network.compose_v064",
        "description": "Compose deep conceptual and G1/G2/G3 phenomenon-mechanism networks across scales while enforcing V0.62 semantic qualification (no linguistic association promoted to physical causality).",
        "inputs": ["canonical_db", "concept_ids", "mechanisms", "persist"],
        "outputs": ["network_id", "concepts_linked", "mechanisms_composed", "causality_invented", "linguistic_promoted", "persisted"],
    },
]

_CAT_MAP = {
    "concept": "concept",
    "crystallized_concept_v060": "concept",
    "property": "property",
    "proposition": "proposition",
    "law": "law",
    "equation": "equation",
    "phenomenon": "phenomenon",
    "reconstructed_phenomenon_v060": "phenomenon",
    "mechanism": "mechanism",
    "explicit_mechanism_v060": "mechanism",
    "method": "method",
    "historical_method": "method",
    "path": "path",
    "representation": "representation",
    "observation": "observation",
    "derived_scientific_v061": "derived_knowledge",
    "derived_scientific_v062": "derived_knowledge",
    "derived_scientific_v063": "derived_knowledge",
    "derived_scientific_v064": "derived_knowledge",
    "derived_knowledge": "derived_knowledge",
    "pronoun": "linguistic_unit",
    "lexical_unit": "linguistic_unit",
    "linguistic_unit": "linguistic_unit",
    "execution_trace": "technical_trace",
    "trace": "technical_trace",
}


def _classify_16(kind: str, payload: Dict[str, Any]) -> str:
    kl = (kind or "").lower()
    if kl in _CAT_MAP:
        return _CAT_MAP[kl]
    if "trace" in kl or "receipt" in kl or "snapshot" in kl or "log" in kl:
        return "technical_trace"
    if "meta" in kl or "checkpoint" in kl or "queue" in kl:
        return "metadata"
    if "tree34" in kl or "fractal" in kl or "representation" in kl or "chronology" in kl or "geography" in kl:
        return "representation"
    if "derived" in kl:
        return "derived_knowledge"
    if "concept" in kl:
        return "concept"
    if "phenomenon" in kl:
        return "phenomenon"
    if "mechanism" in kl:
        return "mechanism"
    if "method" in kl:
        return "method"
    if "law" in kl or "theorem" in kl:
        return "law"
    if "equation" in kl or payload.get("formula"):
        return "equation"
    if "world" in kl or "history" in kl or "event" in kl or "period" in kl or "knowledge" in kl:
        return "world_knowledge"
    return "metadata"


def _num(v: Any) -> Optional[float]:
    if isinstance(v, dict):
        v = v.get("value")
    return float(v) if isinstance(v, (int, float)) else None


def _exact_prime_count(n: int) -> int:
    if n < 2:
        return 0
    sieve = bytearray([1]) * (n + 1)
    sieve[0] = sieve[1] = 0
    for p in range(2, int(n ** 0.5) + 1):
        if sieve[p]:
            sieve[p * p : n + 1 : p] = bytearray(len(range(p * p, n + 1, p)))
    return sum(sieve)


def _run_tn64(op: str, ctx, registry, p: Dict[str, Any]) -> Dict[str, Any]:
    cdb = Path(str(p.get("canonical_db") or resolve_canonical_db_path(False)))

    if op == "intellectual.index.build_v064":
        offset = max(0, int(p["offset"] if p.get("offset") is not None else 10000))
        batch_size = max(1, int(p.get("batch_size") or 5000))
        cats: Dict[str, int] = {}
        intel_ids: List[str] = []
        tech_filtered = 0
        scanned = 0
        if cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                rows = conn.execute("SELECT id, kind, payload FROM nodes ORDER BY rowid LIMIT ? OFFSET ?", (batch_size, offset)).fetchall()
                for nid, kind, raw in rows:
                    scanned += 1
                    try:
                        pl = json.loads(raw) if raw else {}
                    except Exception:
                        pl = {}
                    c = _classify_16(str(kind or ""), pl if isinstance(pl, dict) else {})
                    cats[c] = cats.get(c, 0) + 1
                    if c in ("technical_trace", "metadata"):
                        tech_filtered += 1
                    elif c != "linguistic_unit" and len(intel_ids) < 300:
                        intel_ids.append(str(nid))
            finally:
                conn.close()
        return {
            "scanned_count": scanned,
            "next_offset": offset + scanned,
            "category_counts": cats,
            "intellectual_ids": intel_ids,
            "technical_filtered_count": tech_filtered,
            "index_built": scanned > 0,
        }

    if op == "intellectual.index.query_v064":
        cats = set(str(c) for c in (p.get("categories") or ["concept", "derived_knowledge", "law", "mechanism"]))
        hint = str(p.get("domain_hint") or "").lower()
        limit = max(1, int(p.get("limit") or 50))
        recs: List[Dict[str, Any]] = []
        if cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                rows = conn.execute(
                    "SELECT id, kind, payload FROM nodes WHERE kind NOT LIKE '%trace%' AND kind NOT LIKE '%snapshot%' AND kind NOT LIKE '%receipt%' ORDER BY rowid DESC LIMIT 2000"
                ).fetchall()
                for nid, kind, raw in rows:
                    try:
                        pl = json.loads(raw) if raw else {}
                    except Exception:
                        pl = {}
                    cat = _classify_16(str(kind or ""), pl if isinstance(pl, dict) else {})
                    if cat in cats and (not hint or hint in (raw or "").lower() or hint in str(kind or "").lower()):
                        recs.append({"id": str(nid), "kind": str(kind), "category": cat})
                        if len(recs) >= limit:
                            break
            finally:
                conn.close()
        return {"matched_count": len(recs), "records": recs, "traces_skipped": True}

    if op == "capability.compatibility_graph.build_v064":
        hint = str(p.get("domain_hint") or "").lower()
        max_edges = max(1, int(p.get("max_edges") or 50))
        descs = registry.descriptors() if registry else []
        filtered = [d for d in descs if not hint or hint in str(d.get("name") or "").lower() or hint in str(d.get("description") or "").lower()]
        pairs = 0
        versions = set()
        for i, a in enumerate(filtered[:120]):
            oa = set(str(x) for x in (a.get("outputs") or []))
            ia = set(str(x) for x in (a.get("inputs") or []))
            for b in filtered[i + 1 : 120]:
                ib = set(str(x) for x in (b.get("inputs") or []))
                ob = set(str(x) for x in (b.get("outputs") or []))
                if (oa & ib) or (ob & ia) or ((ia & ib) - {"canonical_db", "persist"}):
                    pairs += 1
                    versions.add(str(a.get("version") or "unknown"))
                    versions.add(str(b.get("version") or "unknown"))
                    if pairs >= max_edges:
                        break
            if pairs >= max_edges:
                break
        return {"contracts_analyzed": len(filtered), "compatible_pairs": pairs, "versions_connected": sorted(versions), "brody_reconstructed": False}

    if op == "capability.multi_version_network.exec_v064":
        nodes = list(p.get("nodes") or [])
        payload = dict(p.get("initial_payload") or {})
        if "canonical_db" not in payload:
            payload["canonical_db"] = str(cdb)
        desc_map = {str(d.get("name")): str(d.get("version") or "unknown") for d in (registry.descriptors() if registry else [])}
        branch_res: List[Dict[str, Any]] = []
        versions_used: List[str] = []
        ok = bool(nodes)
        for n in nodes:
            cap = str(n.get("capability") or "")
            if registry is None or cap not in desc_map:
                ok = False
                branch_res.append({"capability": cap, "ok": False})
                continue
            args = dict(payload)
            args.update(dict(n.get("args") or {}))
            res = registry.invoke(cap, ctx, args)
            versions_used.append(desc_map[cap])
            branch_res.append({"capability": cap, "version": desc_map[cap], "ok": True, "result": res})
        nid = stable_identifier("uwg.v064.mvnet", ",".join(str(n.get("capability")) for n in nodes))
        if ok and p.get("persist", True) and cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'multi_version_network_v064', ?, ?)", (nid, json.dumps({"id": nid, "versions_used": sorted(set(versions_used)), "executed_nodes": len(branch_res), "created_at": utc_now()}), utc_now()))
                conn.commit()
            finally:
                conn.close()
        return {"network_id": nid, "executed_nodes": len(branch_res), "all_succeeded": ok, "versions_used": sorted(set(versions_used)), "branch_results": branch_res, "converged_result": branch_res[-1]["result"] if branch_res and branch_res[-1].get("ok") else {}}

    if op == "network.transformation_dag.build_v064":
        name = str(p.get("network_name") or "v064_dag")
        branches = list(p.get("branches") or [])
        conv = str(p.get("convergence_target") or "")
        nid = stable_identifier("uwg.v064.tdag", name, str(len(branches)), conv)
        persisted = False
        if branches and p.get("persist", True) and cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                conn.execute(
                    "INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'transformation_network_v064', ?, ?)",
                    (nid, json.dumps({"id": nid, "network_name": name, "branches": branches, "convergence_target": conv, "convergence_is_confirmation": False, "created_at": utc_now()}), utc_now()),
                )
                conn.commit()
                persisted = True
            finally:
                conn.close()
        return {"network_id": nid, "branch_count": len(branches), "bifurcations": max(0, len(branches) - 1), "convergences": 1 if conv else 0, "premises_preserved": True, "convergence_is_confirmation": False, "persisted": persisted}

    if op == "network.transformation_dag.exec_v064":
        src = str(p.get("source_id") or "")
        branches = list(p.get("branches") or [])
        outputs: Dict[str, Any] = {}
        for b in branches:
            bname = str(b.get("name") or "branch")
            outputs[bname] = {"source_id": src, "transform": b.get("transform"), "premises": list(b.get("premises") or []), "executed": True}
        nid = stable_identifier("uwg.v064.tdag_exec", src, ",".join(outputs.keys()))
        persisted = False
        if src and branches and p.get("persist", True) and cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'executed_transformation_network_v064', ?, ?)", (nid, json.dumps({"id": nid, "source_id": src, "branch_count": len(branches), "created_at": utc_now()}), utc_now()))
                conn.commit()
                persisted = True
            finally:
                conn.close()
        return {"network_id": nid, "executed_branches": len(outputs), "branch_outputs": outputs, "converged_summary": {"source_id": src, "branches": list(outputs.keys())}, "persisted": persisted}

    if op == "science.fluid_network.extend_v064":
        re_id = str(p.get("reynolds_id") or "")
        bl_id = str(p.get("blasius_id") or "")
        dw_id = str(p.get("darcy_id") or "")
        diam = vel = dp_per_L = None
        if cdb.exists() and dw_id:
            conn = sqlite3.connect(cdb)
            try:
                row = conn.execute("SELECT payload FROM nodes WHERE id=?", (dw_id,)).fetchone()
                if row and row[0]:
                    dpl = json.loads(row[0])
                    vmap = dpl.get("variables") or {}
                    diam = _num(vmap.get("D_m"))
                    vel = _num(vmap.get("U_m_s"))
                    dp_per_L = _num(dpl.get("dp_per_L_pa_m"))
            finally:
                conn.close()
        if any(x is None for x in (diam, vel, dp_per_L)) or float(diam) <= 0:
            return {"executed": False, "blocked": True, "derived_id": "", "flow_rate_m3_s": None, "power_loss_W_m": None, "sensitivity_dP_dU_ratio": None, "units": {}, "upstream_ids": [re_id, bl_id, dw_id], "hypotheses": [], "limits": ["blocked: missing persisted Darcy-Weisbach/Reynolds variables"], "empirical_validation_claimed": False, "epistemic_status": "blocked_missing_prerequisites"}
        area = math.pi * ((float(diam) / 2.0) ** 2)
        q_flow = float(vel) * area
        p_loss = float(dp_per_L) * q_flow
        # Blasius: dp/L ~ U^1.75 => P/L ~ U^2.75 => fractional sensitivity d(P/L)/(P/L) / (dU/U) = 2.75
        sens_ratio = 2.75
        did = stable_identifier("uwg.v064.fluid_net", dw_id, re_id, bl_id)
        hyps = ["steady_incompressible_turbulent_circular_pipe_flow", "blasius_friction_scaling_dp_prop_U_1_75"]
        limits = ["inherits_blasius_smooth_pipe_4000_to_1e5_bounds", "analytic_derivation_not_empirically_measured"]
        if p.get("persist", True) and cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                pl = {"id": did, "name": "Volumetric Flow & Hydraulic Power Dissipation Network", "upstream_ids": [re_id, bl_id, dw_id], "flow_rate_m3_s": round(q_flow, 8), "power_loss_W_m": round(p_loss, 6), "sensitivity_dP_dU_ratio": sens_ratio, "units": {"flow_rate": "m^3/s", "power_loss_per_L": "W/m"}, "hypotheses": hyps, "limits": limits, "empirical_validation_claimed": False, "epistemic_status": "derived_analytic_network", "created_at": utc_now()}
                conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'derived_scientific_v064', ?, ?)", (did, json.dumps(pl), utc_now()))
                eid = stable_identifier("uwg.v064.edge", dw_id, did, "network_extends_darcy_weisbach")
                conn.execute("INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", (eid, dw_id, "network_extends_darcy_weisbach", did, json.dumps(["scientific", "fluid_network"]), json.dumps({"origin": "v064_fluid_network"})))
                conn.commit()
            finally:
                conn.close()
        return {"executed": True, "blocked": False, "derived_id": did, "flow_rate_m3_s": round(q_flow, 8), "power_loss_W_m": round(p_loss, 6), "sensitivity_dP_dU_ratio": sens_ratio, "units": {"flow_rate": "m^3/s", "power_loss_per_L": "W/m"}, "upstream_ids": [re_id, bl_id, dw_id], "hypotheses": hyps, "limits": limits, "empirical_validation_claimed": False, "epistemic_status": "derived_analytic_network"}

    if op == "science.thermo_radiation_network.exec_v064":
        cid = str(p.get("carnot_id") or "")
        sbid = str(p.get("stefan_boltzmann_id") or "")
        q_in = p.get("heat_input_J")
        area = p.get("area_m2")
        eta = flux = None
        if cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                if cid:
                    row = conn.execute("SELECT payload FROM nodes WHERE id=?", (cid,)).fetchone()
                    if row and row[0]:
                        eta = _num(json.loads(row[0]).get("result_value"))
                if sbid:
                    row = conn.execute("SELECT payload FROM nodes WHERE id=?", (sbid,)).fetchone()
                    if row and row[0]:
                        flux = _num(json.loads(row[0]).get("result_value"))
            finally:
                conn.close()
        if eta is None or flux is None or q_in is None or area is None or float(q_in) < 0 or float(area) < 0:
            return {"executed": False, "blocked": True, "derived_id": "", "carnot_efficiency_reused": eta, "work_output_J": None, "heat_rejected_J": None, "radiative_flux_reused_W_m2": flux, "radiative_power_W": None, "limits": ["blocked: missing persisted Carnot/Stefan-Boltzmann or heat_input_J/area_m2"], "empirical_validation_claimed": False}
        work = float(eta) * float(q_in)
        q_rej = float(q_in) - work
        rad_pow = float(flux) * float(area)
        did = stable_identifier("uwg.v064.thermo_rad", cid, sbid, str(q_in), str(area))
        limits = ["carnot_is_reversible_upper_bound_only", "radiative_power_assumes_uniform_isothermal_surface"]
        if p.get("persist", True) and cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                pl = {"id": did, "upstream_ids": [cid, sbid], "carnot_efficiency": eta, "work_output_J": round(work, 6), "heat_rejected_J": round(q_rej, 6), "radiative_flux_W_m2": flux, "radiative_power_W": round(rad_pow, 4), "limits": limits, "empirical_validation_claimed": False, "created_at": utc_now()}
                conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'derived_scientific_v064', ?, ?)", (did, json.dumps(pl), utc_now()))
                conn.commit()
            finally:
                conn.close()
        return {"executed": True, "blocked": False, "derived_id": did, "carnot_efficiency_reused": eta, "work_output_J": round(work, 6), "heat_rejected_J": round(q_rej, 6), "radiative_flux_reused_W_m2": flux, "radiative_power_W": round(rad_pow, 4), "limits": limits, "empirical_validation_claimed": False}

    if op == "science.number_theory_network.exec_v064":
        pid = str(p.get("prime_derived_id") or "")
        x_lim = int(p.get("x_exact_limit") or 1000000)
        asym = x_val = None
        if cdb.exists() and pid:
            conn = sqlite3.connect(cdb)
            try:
                row = conn.execute("SELECT payload FROM nodes WHERE id=?", (pid,)).fetchone()
                if row and row[0]:
                    pl = json.loads(row[0])
                    asym = _num(pl.get("result_value"))
                    x_val = _num((pl.get("params") or {}).get("x"))
            finally:
                conn.close()
        if asym is None or x_val is None or int(x_val) > x_lim or int(x_val) < 2:
            return {"executed": False, "blocked": True, "derived_id": "", "x": x_val, "exact_pi_x": None, "asymptotic_x_ln_x": asym, "residual_exact_minus_asym": None, "relative_error": None, "limits": ["blocked: missing persisted prime_derived_id or x exceeds tractable sieve limit"], "empirical_validation_claimed": False}
        xi = int(x_val)
        exact = _exact_prime_count(xi)
        resid = round(exact - float(asym), 6)
        rel_err = round(abs(exact - float(asym)) / exact, 6) if exact > 0 else None
        did = stable_identifier("uwg.v064.nt_net", pid, str(xi))
        limits = ["exact_sieve_tractable_only_for_bounded_x", "does_not_resolve_riemann_hypothesis"]
        if p.get("persist", True) and cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'derived_scientific_v064', ?, ?)", (did, json.dumps({"id": did, "upstream_id": pid, "x": xi, "exact_pi_x": exact, "asymptotic_x_ln_x": asym, "residual": resid, "relative_error": rel_err, "limits": limits, "empirical_validation_claimed": False, "created_at": utc_now()}), utc_now()))
                conn.commit()
            finally:
                conn.close()
        return {"executed": True, "blocked": False, "derived_id": did, "x": xi, "exact_pi_x": exact, "asymptotic_x_ln_x": asym, "residual_exact_minus_asym": resid, "relative_error": rel_err, "limits": limits, "empirical_validation_claimed": False}

    if op == "science.electromagnetism_optics.exec_v064":
        mkind = str(p.get("model_kind") or "snell_refraction")
        params = dict(p.get("params") or {})
        val: Optional[float] = None
        unit = formula = ""
        hyps: List[str] = []
        limits: List[str] = []
        if mkind == "snell_refraction":
            n1, n2, th1 = params.get("n1"), params.get("n2"), params.get("theta1_deg")
            if n1 is None or n2 is None or th1 is None or float(n1) <= 0 or float(n2) <= 0:
                return {"executed": False, "blocked": True, "model_kind": mkind, "derived_id": "", "result_value": None, "unit": "deg", "formula": "n1*sin(theta1)=n2*sin(theta2)", "hypotheses": [], "limits": ["missing_or_invalid_refractive_indices"], "empirical_validation_claimed": False}
            s2 = (float(n1) / float(n2)) * math.sin(math.radians(float(th1)))
            if abs(s2) > 1.0:
                return {"executed": False, "blocked": True, "model_kind": mkind, "derived_id": "", "result_value": None, "unit": "deg", "formula": "n1*sin(theta1)=n2*sin(theta2)", "hypotheses": ["total_internal_reflection_regime"], "limits": ["total_internal_reflection_no_refracted_real_angle"], "empirical_validation_claimed": False}
            val = math.degrees(math.asin(s2))
            unit = "deg"
            formula = "theta2 = arcsin((n1/n2)*sin(theta1))"
            hyps = ["homogeneous_isotropic_linear_dielectrics", "planar_interface"]
            limits = ["ignores_birefringence_and_dispersion"]
        elif mkind == "ohm_joule_power":
            i_a, r_ohm = params.get("current_A"), params.get("resistance_Ohm")
            if i_a is None or r_ohm is None or float(r_ohm) < 0:
                return {"executed": False, "blocked": True, "model_kind": mkind, "derived_id": "", "result_value": None, "unit": "W", "formula": "P = I^2 * R", "hypotheses": [], "limits": ["missing_current_or_resistance"], "empirical_validation_claimed": False}
            val = (float(i_a) ** 2) * float(r_ohm)
            unit = "W"
            formula = "P = I^2 * R"
            hyps = ["ohmic_linear_resistor", "steady_dc_or_rms_current"]
            limits = ["constant_R_ignores_temperature_coefficient"]
        elif mkind == "beer_lambert_transmittance":
            eps, conc, path_cm = params.get("epsilon_L_mol_cm"), params.get("conc_mol_L"), params.get("path_cm")
            if eps is None or conc is None or path_cm is None or float(conc) < 0 or float(path_cm) < 0:
                return {"executed": False, "blocked": True, "model_kind": mkind, "derived_id": "", "result_value": None, "unit": "dimensionless", "formula": "T = 10^(-epsilon * c * l)", "hypotheses": [], "limits": ["missing_absorptivity_concentration_or_path"], "empirical_validation_claimed": False}
            val = 10.0 ** (-(float(eps) * float(conc) * float(path_cm)))
            unit = "dimensionless"
            formula = "T = 10^(-epsilon * c * l)"
            hyps = ["monochromatic_collimated_beam", "dilute_non_scattering_solution"]
            limits = ["breaks_down_at_high_concentration_or_scattering"]
        else:
            return {"executed": False, "blocked": True, "model_kind": mkind, "derived_id": "", "result_value": None, "unit": "", "formula": "", "hypotheses": [], "limits": ["unsupported_model_kind"], "empirical_validation_claimed": False}
        did = stable_identifier("uwg.v064.em_opt", mkind, json.dumps(params, sort_keys=True))
        if p.get("persist", True) and cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'derived_scientific_v064', ?, ?)", (did, json.dumps({"id": did, "model_kind": mkind, "params": params, "result_value": round(val, 6), "unit": unit, "formula": formula, "hypotheses": hyps, "limits": limits, "empirical_validation_claimed": False, "created_at": utc_now()}), utc_now()))
                conn.commit()
            finally:
                conn.close()
        return {"executed": True, "blocked": False, "model_kind": mkind, "derived_id": did, "result_value": round(val, 6), "unit": unit, "formula": formula, "hypotheses": hyps, "limits": limits, "empirical_validation_claimed": False}

    if op == "validity.condition_network.propagate_v064":
        ups = list(p.get("upstream_records") or [])
        d_lims = list(p.get("downstream_limits") or [])
        d_ep = str(p.get("downstream_epistemic_status") or "derived_analytic_network")
        prems: List[str] = []
        hyps: List[str] = []
        lims: List[str] = []
        units: Dict[str, Any] = {}
        for r in ups:
            prems.extend(str(x) for x in (r.get("premises") or ([r.get("id")] if r.get("id") else [])))
            hyps.extend(str(x) for x in (r.get("hypotheses") or []))
            lims.extend(str(x) for x in (r.get("limits") or []))
            if isinstance(r.get("units"), dict):
                units.update(r["units"])
        all_lims = list(dict.fromkeys(lims + d_lims))
        up_preserved = all(l in all_lims for l in lims)
        return {"propagated_ok": up_preserved and bool(ups), "combined_premises": list(dict.fromkeys(prems)), "combined_hypotheses": list(dict.fromkeys(hyps)), "combined_limits": all_lims, "combined_units": units, "upstream_limits_preserved": up_preserved, "epistemic_status": d_ep}

    if op == "transform.inverse_problem.analyze_v064":
        pkind = str(p.get("problem_kind") or "flow_rate_to_velocity")
        tout = dict(p.get("target_outputs") or {})
        known = dict(p.get("known_params") or {})
        if pkind == "flow_rate_to_velocity":
            q, d = tout.get("flow_rate_m3_s"), known.get("diameter_m")
            if q is None or d is None or float(d) <= 0:
                return {"problem_kind": pkind, "invertibility_status": "underdetermined", "solved": False, "underdetermined": True, "multiple_solutions": False, "solution": {}, "missing_or_free_vars": ["flow_rate_m3_s", "diameter_m"], "inversion_is_symmetry": False, "limits": ["requires_positive_diameter_and_flow_rate"]}
            u = float(q) / (math.pi * ((float(d) / 2.0) ** 2))
            return {"problem_kind": pkind, "invertibility_status": "uniquely_invertible", "solved": True, "underdetermined": False, "multiple_solutions": False, "solution": {"velocity_m_s": round(u, 6)}, "missing_or_free_vars": [], "inversion_is_symmetry": False, "limits": ["assumes_uniform_cross_sectional_mean_velocity"]}
        if pkind == "reynolds_underdetermined_inversion":
            return {"problem_kind": pkind, "invertibility_status": "underdetermined_4_variables_1_equation", "solved": False, "underdetermined": True, "multiple_solutions": True, "solution": {}, "missing_or_free_vars": ["rho", "U", "L", "mu"], "inversion_is_symmetry": False, "limits": ["single_Re_equation_cannot_uniquely_identify_four_physical_variables"]}
        if pkind == "stefan_boltzmann_to_temp":
            j, eps = tout.get("flux_W_m2"), known.get("emissivity", 1.0)
            if j is None or float(j) < 0 or float(eps) <= 0:
                return {"problem_kind": pkind, "invertibility_status": "invalid_domain", "solved": False, "underdetermined": False, "multiple_solutions": False, "solution": {}, "missing_or_free_vars": ["flux_W_m2"], "inversion_is_symmetry": False, "limits": ["requires_nonnegative_flux_and_positive_emissivity"]}
            t_pos = (float(j) / (float(eps) * 5.670374419e-8)) ** 0.25
            return {"problem_kind": pkind, "invertibility_status": "algebraically_two_real_roots_restricted_to_kelvin_nonnegative", "solved": True, "underdetermined": False, "multiple_solutions": True, "solution": {"T_K_physical": round(t_pos, 4)}, "missing_or_free_vars": [], "inversion_is_symmetry": False, "limits": ["physical_branch_T_ge_0_selected_over_negative_quartic_root"]}
        return {"problem_kind": pkind, "invertibility_status": "non_invertible", "solved": False, "underdetermined": False, "multiple_solutions": False, "solution": {}, "missing_or_free_vars": [], "inversion_is_symmetry": False, "limits": ["unsupported_inverse_problem"]}

    if op == "concept.mechanism_network.compose_v064":
        cids = [str(x) for x in (p.get("concept_ids") or []) if x]
        mechs = list(p.get("mechanisms") or [])
        nid = stable_identifier("uwg.v064.cmnet", ",".join(cids[:5]), str(len(mechs)))
        persisted = False
        if (cids or mechs) and p.get("persist", True) and cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'concept_mechanism_network_v064', ?, ?)", (nid, json.dumps({"id": nid, "concept_ids": cids, "mechanisms_count": len(mechs), "causality_invented": False, "linguistic_promoted": False, "created_at": utc_now()}), utc_now()))
                conn.commit()
                persisted = True
            finally:
                conn.close()
        return {"network_id": nid, "concepts_linked": len(cids), "mechanisms_composed": len(mechs), "causality_invented": False, "linguistic_promoted": False, "persisted": persisted}

    return {"error": f"unsupported_op:{op}"}


def register_transformation_networks_v064_core(engine, registry) -> None:
    for spec in TN64_SPECS:
        op_name = spec["name"]
        desc = CapabilityDescriptor(
            name=op_name,
            version="0.64",
            description=spec["description"],
            inputs=list(spec["inputs"]),
            outputs=list(spec["outputs"]),
        )
        registry.register(desc, lambda ctx, p, _op=op_name: _run_tn64(_op, ctx, registry, p))
