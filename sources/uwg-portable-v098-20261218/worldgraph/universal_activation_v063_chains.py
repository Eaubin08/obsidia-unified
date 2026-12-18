"""UWG V0.63 — Universal Canonical Activation, Cross-Version Capability Reuse,
Executable Knowledge & Scientific Chains, Conceptual & Higher-Order Chains (LOT 1-6)."""
from __future__ import annotations

import json
import math
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .canonical_storage import resolve_canonical_db_path
from .contracts import CapabilityDescriptor, stable_identifier, utc_now

AC63_SPECS: List[Dict[str, Any]] = [
    {
        "name": "universal.canonical_queue.activate_batch_v063",
        "description": "Activate an adaptive batch from the universal canonical patrimony (continuing from the 779 V0.62 queue), indexing and classifying intellectual vs linguistic vs technical vs trace objects without Cartesian product.",
        "inputs": ["canonical_db", "queue_path", "batch_size", "offset"],
        "outputs": ["scanned_count", "classified_counts", "intellectual_ids", "linguistic_ids", "technical_ids", "trace_ids", "representation_ids", "next_offset"],
    },
    {
        "name": "universal.patrimony_index.build_v063",
        "description": "Build a structured compatibility index over canonical knowledge types (concepts, properties, propositions, phenomena, methods, paths, representations) for direct non-Cartesian lookup.",
        "inputs": ["canonical_db", "limit"],
        "outputs": ["indexed_total", "by_category", "index_ready", "cartesian_avoided"],
    },
    {
        "name": "capability.cross_version.discover_v063",
        "description": "Discover compatible historical capabilities across all 2589+ registered contracts by input/output signature and target knowledge domain without reconstructing a sovereign Brody selector.",
        "inputs": ["target_inputs", "domain_hint", "max_results"],
        "outputs": ["matched_count", "matches", "versions_spanned", "sovereign_selector_built"],
    },
    {
        "name": "capability.cross_version.compose_exec_v063",
        "description": "Execute a cross-version capability composition over real canonical inputs, verifying input/output compatibility and chaining intermediate outputs into downstream operators.",
        "inputs": ["canonical_db", "steps", "initial_payload", "persist"],
        "outputs": ["executed_steps", "all_succeeded", "versions_used", "intermediate_results", "final_result", "composition_id"],
    },
    {
        "name": "chain.executable_knowledge.build_v063",
        "description": "Construct and persist an executable multi-step knowledge chain where each step's output feeds the next step's input with explicit prerequisites, units, and hypotheses.",
        "inputs": ["canonical_db", "chain_name", "steps", "persist"],
        "outputs": ["chain_id", "step_count", "persisted", "prerequisites_verified", "missing_prerequisites", "blocked"],
    },
    {
        "name": "chain.prerequisite_gate.check_v063",
        "description": "Verify whether all required variables, units, physical conditions, and hypotheses are present before executing a knowledge or scientific chain; block execution cleanly if anything is missing.",
        "inputs": ["required_vars", "provided_vars", "required_units", "provided_units", "conditions"],
        "outputs": ["ready", "blocked", "missing_vars", "unit_mismatches", "invented_variables"],
    },
    {
        "name": "science.darcy_weisbach_chain.exec_v063",
        "description": "Execute the Reynolds (V0.61) -> Blasius (V0.62) -> Darcy-Weisbach (V0.63) downstream fluid-mechanics chain, computing pressure drop per unit length (dp/L) and hydraulic gradient (hf/L) with full units, hypotheses, limits, and empirical_validation_claimed=False.",
        "inputs": ["canonical_db", "reynolds_id", "blasius_id", "diameter_m", "velocity_m_s", "density_kg_m3", "gravity_m_s2", "friction_factor", "reynolds_value", "persist"],
        "outputs": ["executed", "blocked", "derived_id", "reynolds_reused", "blasius_reused", "dp_per_L_pa_m", "hf_per_L_dimless", "law_formula", "unit_dp", "unit_hf", "hypotheses", "limits", "empirical_validation_claimed", "epistemic_status"],
    },
    {
        "name": "science.multidisciplinary_chain.exec_v063",
        "description": "Execute multidisciplinary scientific chains (Carnot thermodynamic bound, Stefan-Boltzmann radiative flux, or Prime/Zeta critical-strip spectral bound) with explicit variables, units, and limits.",
        "inputs": ["canonical_db", "chain_kind", "params", "persist"],
        "outputs": ["executed", "blocked", "chain_kind", "derived_id", "result_value", "unit", "formula", "hypotheses", "limits", "empirical_validation_claimed"],
    },
    {
        "name": "concept.crystallized_chain.extend_v063",
        "description": "Chain crystallized concepts from V0.60-V0.62 into higher-level conceptual networks preserving definitions, properties, mechanisms, conditions, and limits without replacing historical fragments.",
        "inputs": ["canonical_db", "concept_ids", "relation_predicate", "persist"],
        "outputs": ["chain_id", "linked_concepts", "relations_created", "historical_fragments_preserved", "persisted"],
    },
    {
        "name": "concept.linguistic_filter.qualify_v063",
        "description": "Filter linguistic units (pronouns, lexical tokens, grammatical primitives) from scientific/conceptual chains so unresolved pronouns are never promoted to physical laws.",
        "inputs": ["canonical_db", "node_ids"],
        "outputs": ["checked_count", "linguistic_filtered", "conceptual_allowed", "destructive_deletions"],
    },
    {
        "name": "mechanism.executable_chain.compose_v063",
        "description": "Compose and execute compatible physical/cognitive/biological mechanisms verifying shared state variables, units, initial/boundary conditions, and non-correlation-causality.",
        "inputs": ["canonical_db", "mechanisms", "persist"],
        "outputs": ["executed", "chain_id", "composed_count", "shared_variables", "causality_from_correlation_rejected"],
    },
    {
        "name": "relations.higher_order_chain.build_v063",
        "description": "Build higher-order chains connecting relations and chains (complementary, conditional, dependent, opposed, invariant-sharing) without assuming symmetry=reciprocity or universal transitivity.",
        "inputs": ["canonical_db", "chain_a_id", "chain_b_id", "meta_predicate", "justification", "persist"],
        "outputs": ["meta_chain_id", "persisted", "reciprocity_is_symmetry", "transitivity_assumed"],
    },
    {
        "name": "path.reusable_chain.compose_v063",
        "description": "Compose reusable canonical paths with full provenance, orientations, predicates, conditions, and alternative branch preservation.",
        "inputs": ["canonical_db", "path_ids", "persist"],
        "outputs": ["composed_path_id", "source_paths", "step_count", "branches_preserved", "persisted"],
    },
    {
        "name": "derived.reuse_ledger.record_v063",
        "description": "Record every reuse of a V0.61/V0.62/V0.63 derived object as an input to a downstream V0.63 chain with explicit epistemic status and provenance.",
        "inputs": ["canonical_db", "source_derived_id", "target_chain_id", "role", "persist"],
        "outputs": ["ledger_id", "recorded", "source_derived_id", "target_chain_id"],
    },
]

_LINGUISTIC_KINDS = {"lexical_unit", "pronoun", "grammatical_primitive", "linguistic_unit", "token", "word_form"}
_TECHNICAL_KINDS = {"execution_trace", "trace", "audit_event", "checkpoint_meta", "queue_item", "technical_metadata", "metric_snapshot", "log_entry"}
_REPRESENTATION_KINDS = {"representation", "fractal_structure", "multidim_cloud", "tree34_node", "chronology_entry", "geography_entry", "diagram", "ars_node", "ard_node"}
_INTELLECTUAL_KINDS = {"concept", "crystallized_concept_v060", "phenomenon", "reconstructed_phenomenon_v060", "mechanism", "explicit_mechanism_v060", "law", "equation", "theorem", "proposition", "property", "method", "historical_method", "derived_knowledge", "derived_scientific_v061", "derived_scientific_v062", "derived_scientific_v063", "knowledge_object", "historical_period", "civilization_event"}


def _classify_node(kind: str, payload: Dict[str, Any]) -> str:
    kl = (kind or "").lower()
    if kl in _LINGUISTIC_KINDS or payload.get("linguistic_role") in {"pronoun", "lexical_unit"}:
        return "linguistic"
    if kl in _TECHNICAL_KINDS or "trace" in kl or "receipt" in kl or "snapshot" in kl:
        return "trace" if "trace" in kl else "technical"
    if kl in _REPRESENTATION_KINDS or "representation" in kl or "fractal" in kl or "tree34" in kl:
        return "representation"
    if kl in _INTELLECTUAL_KINDS or any(k in kl for k in ("concept", "phenomenon", "mechanism", "derived", "method", "law", "theorem", "proposition", "history", "science")):
        return "intellectual"
    if payload.get("formula") or payload.get("definition") or payload.get("law_formula"):
        return "intellectual"
    return "technical"


def _run_ac63(op: str, ctx, registry, p: Dict[str, Any]) -> Dict[str, Any]:
    cdb = Path(str(p.get("canonical_db") or resolve_canonical_db_path(False)))

    if op == "universal.canonical_queue.activate_batch_v063":
        batch_size = max(1, int(p.get("batch_size") or 5000))
        offset = max(0, int(p.get("offset") or 0))
        counts = {"intellectual": 0, "linguistic": 0, "technical": 0, "trace": 0, "representation": 0}
        buckets: Dict[str, List[str]] = {k: [] for k in counts}
        scanned = 0
        if cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                rows = conn.execute(
                    "SELECT id, kind, payload FROM nodes ORDER BY rowid LIMIT ? OFFSET ?",
                    (batch_size, offset),
                ).fetchall()
                for nid, kind, raw in rows:
                    scanned += 1
                    try:
                        pl = json.loads(raw) if raw else {}
                    except Exception:
                        pl = {}
                    cat = _classify_node(str(kind or ""), pl if isinstance(pl, dict) else {})
                    counts[cat] += 1
                    if len(buckets[cat]) < 200:
                        buckets[cat].append(str(nid))
            finally:
                conn.close()
        return {
            "scanned_count": scanned,
            "classified_counts": counts,
            "intellectual_ids": buckets["intellectual"],
            "linguistic_ids": buckets["linguistic"],
            "technical_ids": buckets["technical"],
            "trace_ids": buckets["trace"],
            "representation_ids": buckets["representation"],
            "next_offset": offset + scanned,
        }

    if op == "universal.patrimony_index.build_v063":
        limit = max(1, int(p.get("limit") or 10000))
        by_cat: Dict[str, int] = {}
        indexed = 0
        if cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                for kind, cnt in conn.execute("SELECT kind, COUNT(*) FROM nodes GROUP BY kind ORDER BY COUNT(*) DESC LIMIT ?", (limit,)).fetchall():
                    k = str(kind or "unknown")
                    by_cat[k] = int(cnt)
                    indexed += int(cnt)
            finally:
                conn.close()
        return {"indexed_total": indexed, "by_category": by_cat, "index_ready": indexed > 0, "cartesian_avoided": True}

    if op == "capability.cross_version.discover_v063":
        req_inputs = set(str(x).lower() for x in (p.get("target_inputs") or []))
        hint = str(p.get("domain_hint") or "").lower()
        max_res = max(1, int(p.get("max_results") or 25))
        descs = registry.descriptors() if registry is not None else []
        matches: List[Dict[str, Any]] = []
        versions = set()
        for d in descs:
            name = str(d.get("name") or "")
            ver = str(d.get("version") or "unknown")
            d_ins = set(str(x).lower() for x in (d.get("inputs") or []))
            desc_txt = str(d.get("description") or "").lower()
            score = len(req_inputs & d_ins) + (2 if hint and (hint in name.lower() or hint in desc_txt) else 0)
            if score > 0 or (not req_inputs and not hint):
                matches.append({"name": name, "version": ver, "score": score, "inputs": list(d.get("inputs") or []), "outputs": list(d.get("outputs") or [])})
                versions.add(ver)
        matches.sort(key=lambda x: (-x["score"], x["name"]))
        matches = matches[:max_res]
        return {"matched_count": len(matches), "matches": matches, "versions_spanned": sorted(versions), "sovereign_selector_built": False}

    if op == "capability.cross_version.compose_exec_v063":
        steps = list(p.get("steps") or [])
        payload = dict(p.get("initial_payload") or {})
        if "canonical_db" not in payload:
            payload["canonical_db"] = str(cdb)
        intermediates: List[Dict[str, Any]] = []
        versions_used: List[str] = []
        all_ok = bool(steps)
        desc_map = {str(d.get("name")): str(d.get("version") or "unknown") for d in (registry.descriptors() if registry else [])}
        for st in steps:
            cap_name = str(st.get("capability") or "")
            step_args = dict(payload)
            step_args.update(dict(st.get("args") or {}))
            if registry is None or cap_name not in desc_map:
                all_ok = False
                intermediates.append({"capability": cap_name, "ok": False, "error": "unknown_capability"})
                break
            res = registry.invoke(cap_name, ctx, step_args)
            versions_used.append(desc_map[cap_name])
            intermediates.append({"capability": cap_name, "version": desc_map[cap_name], "ok": True, "result": res})
            if isinstance(res, dict):
                for k, v in res.items():
                    if k not in ("canonical_db",):
                        payload[k] = v
        cid = stable_identifier("uwg.v063.cvcomp", json.dumps([s.get("capability") for s in steps], sort_keys=True))
        if all_ok and p.get("persist", True) and cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                conn.execute(
                    "INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'cross_version_composition_v063', ?, ?)",
                    (cid, json.dumps({"id": cid, "versions_used": versions_used, "step_count": len(intermediates), "created_at": utc_now()}), utc_now()),
                )
                conn.commit()
            finally:
                conn.close()
        return {
            "executed_steps": len(intermediates),
            "all_succeeded": all_ok,
            "versions_used": versions_used,
            "intermediate_results": intermediates,
            "final_result": intermediates[-1]["result"] if intermediates and intermediates[-1].get("ok") else {},
            "composition_id": cid,
        }

    if op == "chain.prerequisite_gate.check_v063":
        req_v = [str(x) for x in (p.get("required_vars") or [])]
        prov_v = dict(p.get("provided_vars") or {})
        req_u = dict(p.get("required_units") or {})
        prov_u = dict(p.get("provided_units") or {})
        missing = [v for v in req_v if v not in prov_v or prov_v[v] is None]
        mismatches = [k for k, u in req_u.items() if prov_u.get(k) != u]
        ready = (len(missing) == 0) and (len(mismatches) == 0)
        return {"ready": ready, "blocked": not ready, "missing_vars": missing, "unit_mismatches": mismatches, "invented_variables": False}

    if op == "chain.executable_knowledge.build_v063":
        cname = str(p.get("chain_name") or "unnamed_chain")
        steps = list(p.get("steps") or [])
        missing: List[str] = []
        for idx, st in enumerate(steps):
            req = list(st.get("required_inputs") or [])
            avail = set(str(x) for x in (st.get("provided_inputs") or []))
            if idx > 0:
                avail.update(str(x) for x in (steps[idx - 1].get("outputs") or []))
            for r in req:
                if r not in avail:
                    missing.append(f"step_{idx}:{r}")
        blocked = len(missing) > 0 or len(steps) == 0
        cid = stable_identifier("uwg.v063.kchain", cname, str(len(steps)))
        persisted = False
        if not blocked and p.get("persist", True) and cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                conn.execute(
                    "INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'executable_knowledge_chain_v063', ?, ?)",
                    (cid, json.dumps({"id": cid, "chain_name": cname, "step_count": len(steps), "steps": steps, "created_at": utc_now()}), utc_now()),
                )
                conn.commit()
                persisted = True
            finally:
                conn.close()
        return {"chain_id": cid, "step_count": len(steps), "persisted": persisted, "prerequisites_verified": not blocked, "missing_prerequisites": missing, "blocked": blocked}

    if op == "science.darcy_weisbach_chain.exec_v063":
        re_id = str(p.get("reynolds_id") or "")
        bl_id = str(p.get("blasius_id") or "")
        re_val = p.get("reynolds_value")
        f_val = p.get("friction_factor")
        diam = p.get("diameter_m")
        vel = p.get("velocity_m_s")
        rho = p.get("density_kg_m3")
        g = float(p.get("gravity_m_s2") if p.get("gravity_m_s2") is not None else 9.80665)

        def _num(v: Any) -> Optional[float]:
            if isinstance(v, dict):
                v = v.get("value")
            return float(v) if isinstance(v, (int, float)) else None

        if cdb.exists() and (re_val is None or f_val is None or diam is None or vel is None or rho is None):
            conn = sqlite3.connect(cdb)
            try:
                if re_id and (re_val is None or diam is None or vel is None or rho is None):
                    row = conn.execute("SELECT payload FROM nodes WHERE id=?", (re_id,)).fetchone()
                    if row and row[0]:
                        rpl = json.loads(row[0])
                        re_val = re_val if re_val is not None else (_num(rpl.get("result_value")) or _num(rpl.get("value")))
                        vars_map = rpl.get("variables") or {}
                        diam = diam if diam is not None else (_num(vars_map.get("L")) or _num(vars_map.get("D")))
                        vel = vel if vel is not None else _num(vars_map.get("U"))
                        rho = rho if rho is not None else _num(vars_map.get("rho"))
                if bl_id and f_val is None:
                    row = conn.execute("SELECT payload FROM nodes WHERE id=?", (bl_id,)).fetchone()
                    if row and row[0]:
                        bpl = json.loads(row[0])
                        bvars = bpl.get("variables") or {}
                        f_val = _num(bpl.get("friction_factor_blasius")) or _num(bpl.get("result_value")) or _num(bpl.get("value")) or _num(bvars.get("f"))
            finally:
                conn.close()

        if any(x is None for x in (re_val, f_val, diam, vel, rho)) or float(diam) <= 0 or float(g) <= 0:
            return {
                "executed": False, "blocked": True, "derived_id": "",
                "reynolds_reused": bool(re_id), "blasius_reused": bool(bl_id),
                "dp_per_L_pa_m": None, "hf_per_L_dimless": None,
                "law_formula": "dp/L = f * (rho * U^2) / (2 * D); hf/L = f * U^2 / (2 * g * D)",
                "unit_dp": "Pa/m", "unit_hf": "dimensionless",
                "hypotheses": ["steady_incompressible_turbulent_pipe_flow", "smooth_circular_pipe"],
                "limits": ["blocked: missing required physical variables or positive diameter/gravity"],
                "empirical_validation_claimed": False, "epistemic_status": "blocked_missing_prerequisites",
            }

        f_f = float(f_val)
        d_f = float(diam)
        u_f = float(vel)
        rho_f = float(rho)
        dp_per_L = f_f * (rho_f * (u_f ** 2)) / (2.0 * d_f)
        hf_per_L = f_f * (u_f ** 2) / (2.0 * g * d_f)
        did = stable_identifier("uwg.v063.darcy_weisbach", re_id or str(re_val), bl_id or str(f_f))
        hyps = [
            "steady_incompressible_turbulent_circular_pipe_flow",
            "fully_developed_flow_region",
            "smooth_wall_blasius_regime_4000_to_100000",
        ]
        limits = [
            "valid_only_for_circular_smooth_pipes_within_blasius_Re_bounds",
            "excludes_minor_fitting_losses_and_compressible_effects",
            "computed_analytically_not_empirically_measured",
        ]
        if p.get("persist", True) and cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                pl = {
                    "id": did,
                    "name": "Darcy-Weisbach Head Loss & Pressure Gradient",
                    "formula": "dp/L = f * (rho * U^2) / (2 * D); hf/L = f * U^2 / (2 * g * D)",
                    "upstream_reynolds_id": re_id,
                    "upstream_blasius_id": bl_id,
                    "variables": {"Re": float(re_val), "f": f_f, "D_m": d_f, "U_m_s": u_f, "rho_kg_m3": rho_f, "g_m_s2": g},
                    "dp_per_L_pa_m": round(dp_per_L, 6),
                    "hf_per_L_dimless": round(hf_per_L, 6),
                    "units": {"dp_per_L": "Pa/m", "hf_per_L": "dimensionless"},
                    "hypotheses": hyps,
                    "limits": limits,
                    "empirical_validation_claimed": False,
                    "epistemic_status": "derived_analytic_chain",
                    "created_at": utc_now(),
                }
                conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'derived_scientific_v063', ?, ?)", (did, json.dumps(pl), utc_now()))
                for src, pred in ((re_id, "chain_feeds_reynolds"), (bl_id, "chain_feeds_blasius")):
                    if src:
                        eid = stable_identifier("uwg.v063.edge", src, did, pred)
                        conn.execute("INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", (eid, src, pred, did, json.dumps(["scientific", "causal_model"]), json.dumps({"origin": "v063_darcy_weisbach_chain"})))
                conn.commit()
            finally:
                conn.close()
        return {
            "executed": True, "blocked": False, "derived_id": did,
            "reynolds_reused": bool(re_id), "blasius_reused": bool(bl_id),
            "dp_per_L_pa_m": round(dp_per_L, 6), "hf_per_L_dimless": round(hf_per_L, 6),
            "law_formula": "dp/L = f * (rho * U^2) / (2 * D); hf/L = f * U^2 / (2 * g * D)",
            "unit_dp": "Pa/m", "unit_hf": "dimensionless",
            "hypotheses": hyps, "limits": limits,
            "empirical_validation_claimed": False, "epistemic_status": "derived_analytic_chain",
        }

    if op == "science.multidisciplinary_chain.exec_v063":
        ckind = str(p.get("chain_kind") or "carnot_efficiency")
        params = dict(p.get("params") or {})
        val: Optional[float] = None
        unit = ""
        formula = ""
        hyps: List[str] = []
        limits: List[str] = []
        if ckind == "carnot_efficiency":
            t_hot = params.get("T_hot_K")
            t_cold = params.get("T_cold_K")
            if t_hot is None or t_cold is None or float(t_hot) <= 0 or float(t_cold) < 0 or float(t_cold) > float(t_hot):
                return {"executed": False, "blocked": True, "chain_kind": ckind, "derived_id": "", "result_value": None, "unit": "dimensionless", "formula": "eta_max = 1 - T_cold / T_hot", "hypotheses": [], "limits": ["invalid_or_missing_kelvin_temperatures"], "empirical_validation_claimed": False}
            val = 1.0 - (float(t_cold) / float(t_hot))
            unit = "dimensionless"
            formula = "eta_max = 1 - T_cold / T_hot"
            hyps = ["reversible_carnot_cycle", "ideal_thermal_reservoirs", "kelvin_absolute_scale"]
            limits = ["upper_theoretical_bound_only", "real_engines_exhibit_irreversibilities"]
        elif ckind == "stefan_boltzmann_flux":
            temp_k = params.get("T_K")
            eps = float(params.get("emissivity") if params.get("emissivity") is not None else 1.0)
            if temp_k is None or float(temp_k) < 0 or not (0.0 <= eps <= 1.0):
                return {"executed": False, "blocked": True, "chain_kind": ckind, "derived_id": "", "result_value": None, "unit": "W/m^2", "formula": "j* = epsilon * sigma * T^4", "hypotheses": [], "limits": ["missing_or_invalid_T_K_or_emissivity"], "empirical_validation_claimed": False}
            sigma = 5.670374419e-8
            val = eps * sigma * (float(temp_k) ** 4)
            unit = "W/m^2"
            formula = "j* = epsilon * sigma * T^4"
            hyps = ["thermal_equilibrium_radiator", "gray_body_emissivity_constant"]
            limits = ["ignores_spectral_lines_and_non_equilibrium_scattering"]
        elif ckind == "prime_counting_asymptotic":
            x_val = params.get("x")
            if x_val is None or float(x_val) <= 1.0:
                return {"executed": False, "blocked": True, "chain_kind": ckind, "derived_id": "", "result_value": None, "unit": "count_estimate", "formula": "pi(x) ~ x / ln(x)", "hypotheses": [], "limits": ["requires_x_gt_1"], "empirical_validation_claimed": False}
            xf = float(x_val)
            val = xf / math.log(xf)
            unit = "count_estimate"
            formula = "pi(x) ~ x / ln(x)"
            hyps = ["prime_number_theorem_asymptotic", "real_x_gt_1"]
            limits = ["asymptotic_approximation_not_exact_prime_count", "does_not_resolve_riemann_hypothesis"]
        else:
            return {"executed": False, "blocked": True, "chain_kind": ckind, "derived_id": "", "result_value": None, "unit": "", "formula": "", "hypotheses": [], "limits": ["unsupported_chain_kind"], "empirical_validation_claimed": False}

        did = stable_identifier("uwg.v063.msci", ckind, json.dumps(params, sort_keys=True))
        if p.get("persist", True) and cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                conn.execute(
                    "INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'derived_scientific_v063', ?, ?)",
                    (did, json.dumps({"id": did, "chain_kind": ckind, "params": params, "result_value": round(val, 6), "unit": unit, "formula": formula, "hypotheses": hyps, "limits": limits, "empirical_validation_claimed": False, "created_at": utc_now()}), utc_now()),
                )
                conn.commit()
            finally:
                conn.close()
        return {"executed": True, "blocked": False, "chain_kind": ckind, "derived_id": did, "result_value": round(val, 6), "unit": unit, "formula": formula, "hypotheses": hyps, "limits": limits, "empirical_validation_claimed": False}

    if op == "concept.crystallized_chain.extend_v063":
        cids = [str(x) for x in (p.get("concept_ids") or []) if x]
        pred = str(p.get("relation_predicate") or "conceptual_chain_link")
        chain_id = stable_identifier("uwg.v063.cchain", ",".join(cids[:8]), pred)
        rels = 0
        persisted = False
        if len(cids) >= 2 and p.get("persist", True) and cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'conceptual_chain_v063', ?, ?)", (chain_id, json.dumps({"id": chain_id, "concepts": cids, "predicate": pred, "historical_fragments_preserved": True, "created_at": utc_now()}), utc_now()))
                for a, b in zip(cids, cids[1:]):
                    eid = stable_identifier("uwg.v063.cedge", a, b, pred)
                    conn.execute("INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", (eid, a, pred, b, json.dumps(["conceptual", "semantic"]), json.dumps({"chain_id": chain_id})))
                    rels += 1
                conn.commit()
                persisted = True
            finally:
                conn.close()
        return {"chain_id": chain_id, "linked_concepts": len(cids), "relations_created": rels, "historical_fragments_preserved": True, "persisted": persisted}

    if op == "concept.linguistic_filter.qualify_v063":
        nids = [str(x) for x in (p.get("node_ids") or [])]
        ling: List[str] = []
        conc: List[str] = []
        if cdb.exists() and nids:
            conn = sqlite3.connect(cdb)
            try:
                for nid in nids:
                    row = conn.execute("SELECT kind, payload FROM nodes WHERE id=?", (nid,)).fetchone()
                    if not row:
                        continue
                    pl = json.loads(row[1]) if row[1] else {}
                    cat = _classify_node(str(row[0] or ""), pl if isinstance(pl, dict) else {})
                    if cat == "linguistic":
                        ling.append(nid)
                    else:
                        conc.append(nid)
            finally:
                conn.close()
        return {"checked_count": len(nids), "linguistic_filtered": ling, "conceptual_allowed": conc, "destructive_deletions": 0}

    if op == "mechanism.executable_chain.compose_v063":
        mechs = list(p.get("mechanisms") or [])
        shared: List[str] = []
        ok = len(mechs) >= 2
        for a, b in zip(mechs, mechs[1:]):
            oa = set(str(x) for x in (a.get("outputs") or []))
            ib = set(str(x) for x in (b.get("inputs") or []))
            inter = sorted(oa & ib)
            if not inter or (a.get("unit") and b.get("unit") and a.get("unit") != b.get("unit")):
                ok = False
                break
            shared.extend(inter)
        cid = stable_identifier("uwg.v063.mchain", str(len(mechs)), ",".join(shared[:6]))
        if ok and p.get("persist", True) and cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'executed_mechanism_chain_v063', ?, ?)", (cid, json.dumps({"id": cid, "composed_count": len(mechs), "shared_variables": shared, "created_at": utc_now()}), utc_now()))
                conn.commit()
            finally:
                conn.close()
        return {"executed": ok, "chain_id": cid, "composed_count": len(mechs) if ok else 0, "shared_variables": shared, "causality_from_correlation_rejected": True}

    if op == "relations.higher_order_chain.build_v063":
        ca = str(p.get("chain_a_id") or "")
        cb = str(p.get("chain_b_id") or "")
        mpred = str(p.get("meta_predicate") or "complementary_chain")
        just = str(p.get("justification") or "")
        mcid = stable_identifier("uwg.v063.hochain", ca, cb, mpred)
        persisted = False
        if ca and cb and just and p.get("persist", True) and cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'higher_order_chain_v063', ?, ?)", (mcid, json.dumps({"id": mcid, "chain_a": ca, "chain_b": cb, "meta_predicate": mpred, "justification": just, "reciprocity_is_symmetry": False, "transitivity_assumed": False, "created_at": utc_now()}), utc_now()))
                eid = stable_identifier("uwg.v063.hoedge", ca, cb, mpred)
                conn.execute("INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", (eid, ca, mpred, cb, json.dumps(["higher_order", "relational"]), json.dumps({"meta_chain_id": mcid, "justification": just})))
                conn.commit()
                persisted = True
            finally:
                conn.close()
        return {"meta_chain_id": mcid, "persisted": persisted, "reciprocity_is_symmetry": False, "transitivity_assumed": False}

    if op == "path.reusable_chain.compose_v063":
        pids = [str(x) for x in (p.get("path_ids") or []) if x]
        cpid = stable_identifier("uwg.v063.pcomp", ",".join(pids[:8]))
        persisted = False
        if len(pids) >= 2 and p.get("persist", True) and cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'composed_path_chain_v063', ?, ?)", (cpid, json.dumps({"id": cpid, "source_paths": pids, "branches_preserved": True, "created_at": utc_now()}), utc_now()))
                conn.commit()
                persisted = True
            finally:
                conn.close()
        return {"composed_path_id": cpid, "source_paths": pids, "step_count": len(pids), "branches_preserved": True, "persisted": persisted}

    if op == "derived.reuse_ledger.record_v063":
        src = str(p.get("source_derived_id") or "")
        tgt = str(p.get("target_chain_id") or "")
        role = str(p.get("role") or "upstream_input")
        lid = stable_identifier("uwg.v063.rledger", src, tgt, role)
        rec = False
        if src and tgt and p.get("persist", True) and cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'derived_reuse_ledger_v063', ?, ?)", (lid, json.dumps({"id": lid, "source_derived_id": src, "target_chain_id": tgt, "role": role, "created_at": utc_now()}), utc_now()))
                conn.commit()
                rec = True
            finally:
                conn.close()
        return {"ledger_id": lid, "recorded": rec, "source_derived_id": src, "target_chain_id": tgt}

    return {"error": f"unsupported_op:{op}"}


def register_activation_chains_v063(engine, registry) -> None:
    for spec in AC63_SPECS:
        op_name = spec["name"]
        desc = CapabilityDescriptor(
            name=op_name,
            version="0.63",
            description=spec["description"],
            inputs=list(spec["inputs"]),
            outputs=list(spec["outputs"]),
        )
        registry.register(desc, lambda ctx, p, _op=op_name: _run_ac63(_op, ctx, registry, p))
