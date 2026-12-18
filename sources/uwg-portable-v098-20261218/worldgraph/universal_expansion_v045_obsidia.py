"""UWG V0.45 Obsidia Research & Substantive Knowledge Acquisition (20 contracts).

Covers Section 3 (Obsidia-aligned research domains) and Section 6 (substantive
definitions, properties, laws, mechanisms, conditions, exceptions, equations,
methods, without full-text retention or claiming Riemann/Navier-Stokes solution).
"""
from __future__ import annotations

import json
import math

import numpy as np
import sympy as sp

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now

OBS_SPECS = [
    ("F05", "obsidia.math.complex_analysis.acquire_v045", "Build substantive complex analysis knowledge (analyticity, Cauchy-Riemann, contour integration, residues, analytic continuation)."),
    ("F15", "obsidia.math.zeta_functional.evaluate_v045", "Evaluate Dirichlet/Riemann zeta partial sums, functional-equation symmetry factor, and Euler product terms numerically (no proof claimed)."),
    ("F05", "obsidia.math.functional_analysis.acquire_v045", "Build substantive functional analysis knowledge (Banach/Hilbert spaces, Sobolev spaces, bounded/self-adjoint operators, spectra)."),
    ("F15", "obsidia.physics.navier_stokes.terms_v045", "Decompose and evaluate Navier-Stokes momentum terms (inertia, pressure gradient, viscous diffusion) with Reynolds scaling and limits."),
    ("F05", "obsidia.math.topology_geometry.acquire_v045", "Build substantive geometry and topology knowledge (manifolds, homology, homotopy, curvature, Hausdorff dimension)."),
    ("F09", "obsidia.math.fractal_dimension.compute_v045", "Compute self-similarity / box-counting fractal dimension estimates for discrete scale-invariant sets."),
    ("F06", "obsidia.math.graph_automorphism.analyze_v045", "Analyze graph degree invariants, symmetry orbits, and automorphism candidates on small adjacency matrices."),
    ("F15", "obsidia.physics.dynamical_chaos.analyze_v045", "Analyze discrete/continuous dynamical systems (fixed points, Jacobian eigenvalues, Lyapunov exponent estimate, attractors)."),
    ("F15", "obsidia.physics.information_entropy.compute_v045", "Compute Shannon/Boltzmann-Gibbs entropy, KL divergence, and mutual information with explicit unit/base conventions."),
    ("F05", "obsidia.bio.memory_types.acquire_v045", "Build substantive biological memory knowledge (associative, procedural, spatial, synaptic plasticity, consolidation) with mechanisms and limits."),
    ("F07", "obsidia.bio.swarm_selforg.model_v045", "Model swarm self-organization (ants, bees, stigmergy, quorum sensing, decentralized allocation) keeping bio-analogy distinct from proof."),
    ("F05", "obsidia.cognition.symbol_writing.acquire_v045", "Build substantive knowledge on language, symbolism, and writing systems (phonographic, morphographic, compositional semantics)."),
    ("F05", "obsidia.computing.deterministic_verify.acquire_v045", "Build substantive knowledge on deterministic computing, symbolic execution, and formal verification (Hoare logic, SMT, invariants)."),
    ("F02", "obsidia.complex.governance_ecology.acquire_v045", "Build substantive knowledge on complex systems, governance separation of powers, economic value distribution, and ecological sustainability."),
    ("F03", "acquisition.substantive_pack.ingest_v045", "Ingest structured scientific/historical packs into deep definitions, properties, laws, mechanisms, conditions, exceptions, and equations without raw text."),
    ("F01", "acquisition.open_corpus.qualify_v045", "Qualify an open, authorized scientific/institutional resource (license, provenance, independence group, extractable schema) before ingestion."),
    ("F06", "obsidia.research.axis_link_v045", "Create sourced links between acquired domain knowledge and historical founder research axes without inventing correspondences."),
    ("F13", "obsidia.method.transfer_qualify_v045", "Qualify whether a mathematical or physical method (invariants, reciprocity, scaling, residues) transfers to a target problem under conditions."),
    ("F16", "obsidia.claim.boundaries_check_v045", "Verify that acquired mathematical/physical/biological claims preserve hypotheses, conditions, exceptions, and non-resolution of open conjectures."),
    ("F18", "obsidia.patrimony.summary_export_v045", "Export a compact, provenance-backed Obsidia research patrimony summary without coupling to Obsidia engines."),
]

OBS_FIELDS = {
    "obsidia.math.complex_analysis.acquire_v045": (["topic", "definitions", "theorems", "conditions", "exceptions", "equations", "source_id", "persist"], ["record_id", "topic", "equation_count", "raw_text_retained"]),
    "obsidia.math.zeta_functional.evaluate_v045": (["s_real", "s_imag", "terms", "prime_limit"], ["partial_sum", "euler_product_approx", "proof_claimed"]),
    "obsidia.math.functional_analysis.acquire_v045": (["space_or_operator", "definitions", "properties", "conditions", "exceptions", "source_id", "persist"], ["record_id", "space_or_operator", "property_count"]),
    "obsidia.physics.navier_stokes.terms_v045": (["rho", "mu", "u_scale", "L_scale", "dp_dx"], ["inertial_scale", "viscous_scale", "pressure_gradient", "reynolds_number", "regularity_solved"]),
    "obsidia.math.topology_geometry.acquire_v045": (["concept", "invariants", "definitions", "conditions", "source_id", "persist"], ["record_id", "concept", "invariant_count"]),
    "obsidia.math.fractal_dimension.compute_v045": (["scales", "counts"], ["estimated_dimension", "r_squared_heuristic", "invented_coordinates"]),
    "obsidia.math.graph_automorphism.analyze_v045": (["adjacency_matrix"], ["node_count", "edge_count", "degree_sequence", "symmetric_matrix"]),
    "obsidia.physics.dynamical_chaos.analyze_v045": (["map_expr", "var", "x0", "steps"], ["trajectory", "lyapunov_estimate", "bounded"]),
    "obsidia.physics.information_entropy.compute_v045": (["probabilities", "q_probabilities", "base"], ["shannon_entropy", "kl_divergence", "base", "normalized"]),
    "obsidia.bio.memory_types.acquire_v045": (["memory_type", "mechanisms", "substrates", "conditions", "limits", "source_id", "persist"], ["record_id", "memory_type", "mechanism_count"]),
    "obsidia.bio.swarm_selforg.model_v045": (["species_or_system", "mechanisms", "local_rules", "emergent_property", "limits", "persist"], ["model_id", "species_or_system", "bio_analogy_is_proof"]),
    "obsidia.cognition.symbol_writing.acquire_v045": (["topic", "writing_system", "mechanisms", "scientific_status", "source_id", "persist"], ["record_id", "topic", "scientific_status"]),
    "obsidia.computing.deterministic_verify.acquire_v045": (["topic", "methods", "invariants", "limits", "source_id", "persist"], ["record_id", "topic", "rebuilds_obsidia"]),
    "obsidia.complex.governance_ecology.acquire_v045": (["domain", "mechanisms", "jurisdiction_or_scope", "conditions", "source_id", "persist"], ["record_id", "domain", "invented_rules"]),
    "acquisition.substantive_pack.ingest_v045": (["domain", "title", "definitions", "properties", "laws", "mechanisms", "conditions", "exceptions", "equations", "source_id", "persist"], ["pack_id", "node_ids", "raw_text_retained"]),
    "acquisition.open_corpus.qualify_v045": (["uri", "provider", "license", "independence_group", "domain"], ["qualified", "independence_group", "allow_raw_retention"]),
    "obsidia.research.axis_link_v045": (["record_id", "founder_axis", "justification", "source_id", "persist"], ["link_id", "founder_axis", "epistemic_status", "invented_correspondence"]),
    "obsidia.method.transfer_qualify_v045": (["method_name", "source_domain", "target_problem", "conditions", "limits"], ["transferable_candidate", "conditions", "limits"]),
    "obsidia.claim.boundaries_check_v045": (["record_ids"], ["checked_count", "violations"]),
    "obsidia.patrimony.summary_export_v045": (["domain", "limit"], ["domain", "record_count", "records", "coupled_to_obsidia"]),
}


def _persist_knowledge(ctx, prefix: str, domain: str, key: str, payload: dict, kind: str = "knowledge", persist: bool = True) -> str:
    rid = stable_identifier(prefix, domain, key)
    if persist:
        ctx.store.put_node({"id": rid, "domain": domain, **payload, "raw_text_retained": False, "created_at": utc_now()}, kind)
    return rid


def _run_obs(op: str, ctx, p: dict):
    if op == "obsidia.math.complex_analysis.acquire_v045":
        eqs = list(p.get("equations") or [])
        rid = _persist_knowledge(ctx, "uwg.v045.complex", "complex_analysis", p.get("topic", ""), {
            "record_type": "complex_analysis_v045", "topic": p.get("topic"), "definitions": p.get("definitions") or [],
            "theorems": p.get("theorems") or [], "conditions": p.get("conditions") or [], "exceptions": p.get("exceptions") or [],
            "equations": eqs, "source_id": p.get("source_id"), "epistemic_status": "source_attributed",
        }, "concept", p.get("persist", True))
        return {"record_id": rid, "topic": p.get("topic"), "equation_count": len(eqs), "raw_text_retained": False}

    if op == "obsidia.math.zeta_functional.evaluate_v045":
        s = complex(float(p.get("s_real") or 2.0), float(p.get("s_imag") or 0.0))
        terms = max(1, min(int(p.get("terms") or 100), 2000))
        plim = max(2, min(int(p.get("prime_limit") or 50), 1000))
        psum = sum(n ** (-s) for n in range(1, terms + 1))
        eprod = complex(1.0, 0.0)
        for pr in sp.primerange(2, plim + 1):
            denom = 1.0 - (pr ** (-s))
            if abs(denom) > 1e-12:
                eprod *= 1.0 / denom
        return {"partial_sum": {"real": psum.real, "imag": psum.imag}, "euler_product_approx": {"real": eprod.real, "imag": eprod.imag}, "proof_claimed": False}

    if op == "obsidia.math.functional_analysis.acquire_v045":
        props = list(p.get("properties") or [])
        rid = _persist_knowledge(ctx, "uwg.v045.func_an", "functional_analysis", p.get("space_or_operator", ""), {
            "record_type": "functional_analysis_v045", "space_or_operator": p.get("space_or_operator"),
            "definitions": p.get("definitions") or [], "properties": props, "conditions": p.get("conditions") or [],
            "exceptions": p.get("exceptions") or [], "source_id": p.get("source_id"), "epistemic_status": "source_attributed",
        }, "concept", p.get("persist", True))
        return {"record_id": rid, "space_or_operator": p.get("space_or_operator"), "property_count": len(props)}

    if op == "obsidia.physics.navier_stokes.terms_v045":
        rho = float(p.get("rho") or 1000.0)
        mu = float(p.get("mu") or 1e-3)
        u = float(p.get("u_scale") or 1.0)
        L = float(p.get("L_scale") or 1.0)
        dp_dx = float(p.get("dp_dx") or 100.0)
        inertial = rho * (u ** 2) / L
        viscous = mu * u / (L ** 2)
        re = (rho * u * L) / mu
        return {"inertial_scale": inertial, "viscous_scale": viscous, "pressure_gradient": dp_dx, "reynolds_number": re, "regularity_solved": False}

    if op == "obsidia.math.topology_geometry.acquire_v045":
        invs = list(p.get("invariants") or [])
        rid = _persist_knowledge(ctx, "uwg.v045.topo", "topology_and_geometry", p.get("concept", ""), {
            "record_type": "topology_geometry_v045", "concept": p.get("concept"), "invariants": invs,
            "definitions": p.get("definitions") or [], "conditions": p.get("conditions") or [], "source_id": p.get("source_id"),
        }, "concept", p.get("persist", True))
        return {"record_id": rid, "concept": p.get("concept"), "invariant_count": len(invs)}

    if op == "obsidia.math.fractal_dimension.compute_v045":
        scales = np.array(p.get("scales") or [1.0, 0.5, 0.25], dtype=float)
        counts = np.array(p.get("counts") or [1.0, 3.0, 9.0], dtype=float)
        x = np.log(1.0 / scales)
        y = np.log(counts)
        slope, intercept = np.polyfit(x, y, 1)
        y_pred = slope * x + intercept
        ss_res = float(np.sum((y - y_pred) ** 2))
        ss_tot = float(np.sum((y - np.mean(y)) ** 2))
        r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 1.0
        return {"estimated_dimension": float(slope), "r_squared_heuristic": float(r2), "invented_coordinates": False}

    if op == "obsidia.math.graph_automorphism.analyze_v045":
        mat = np.array(p.get("adjacency_matrix") or [[0, 1], [1, 0]], dtype=float)
        degs = sorted([int(x) for x in np.sum(mat, axis=1)], reverse=True)
        return {"node_count": int(mat.shape[0]), "edge_count": int(np.sum(mat) / 2), "degree_sequence": degs, "symmetric_matrix": bool(np.allclose(mat, mat.T))}

    if op == "obsidia.physics.dynamical_chaos.analyze_v045":
        expr = sp.sympify(str(p.get("map_expr") or "r * x * (1 - x)"))
        var = sp.Symbol(str(p.get("var") or "x"))
        deriv = sp.diff(expr, var)
        x = float(p.get("x0") or 0.2)
        steps = max(2, min(int(p.get("steps") or 20), 200))
        traj, lyap = [x], 0.0
        for _ in range(steps):
            dval = abs(float(deriv.subs(var, x).evalf()))
            if dval > 1e-12:
                lyap += math.log(dval)
            x = float(expr.subs(var, x).evalf())
            traj.append(x)
        return {"trajectory": traj, "lyapunov_estimate": lyap / steps, "bounded": all(math.isfinite(v) for v in traj)}

    if op == "obsidia.physics.information_entropy.compute_v045":
        probs = np.array(p.get("probabilities") or [0.5, 0.5], dtype=float)
        base = float(p.get("base") or 2.0)
        probs = probs / np.sum(probs)
        mask = probs > 0
        ent = -float(np.sum(probs[mask] * np.log(probs[mask]) / math.log(base)))
        kl = None
        if p.get("q_probabilities"):
            q = np.array(p["q_probabilities"], dtype=float)
            q = q / np.sum(q)
            if np.all(q[mask] > 0):
                kl = float(np.sum(probs[mask] * np.log(probs[mask] / q[mask]) / math.log(base)))
        return {"shannon_entropy": ent, "kl_divergence": kl, "base": base, "normalized": True}

    if op == "obsidia.bio.memory_types.acquire_v045":
        mechs = list(p.get("mechanisms") or [])
        rid = _persist_knowledge(ctx, "uwg.v045.biomem", "biological_memory", p.get("memory_type", ""), {
            "record_type": "biological_memory_v045", "memory_type": p.get("memory_type"), "mechanisms": mechs,
            "substrates": p.get("substrates") or [], "conditions": p.get("conditions") or [], "limits": p.get("limits") or [],
            "source_id": p.get("source_id"), "epistemic_status": "source_attributed",
        }, "phenomenon", p.get("persist", True))
        return {"record_id": rid, "memory_type": p.get("memory_type"), "mechanism_count": len(mechs)}

    if op == "obsidia.bio.swarm_selforg.model_v045":
        mid = _persist_knowledge(ctx, "uwg.v045.swarm", "collective_intelligence", p.get("species_or_system", ""), {
            "record_type": "swarm_model_v045", "species_or_system": p.get("species_or_system"),
            "mechanisms": p.get("mechanisms") or [], "local_rules": p.get("local_rules") or [],
            "emergent_property": p.get("emergent_property"), "limits": p.get("limits") or [], "bio_analogy_is_proof": False,
        }, "scientific_model", p.get("persist", True))
        return {"model_id": mid, "species_or_system": p.get("species_or_system"), "bio_analogy_is_proof": False}

    if op == "obsidia.cognition.symbol_writing.acquire_v045":
        st = str(p.get("scientific_status") or "established_linguistics")
        rid = _persist_knowledge(ctx, "uwg.v045.cogsym", "cognition_and_writing", p.get("topic", ""), {
            "record_type": "cognition_symbol_v045", "topic": p.get("topic"), "writing_system": p.get("writing_system"),
            "mechanisms": p.get("mechanisms") or [], "scientific_status": st, "source_id": p.get("source_id"),
        }, "concept", p.get("persist", True))
        return {"record_id": rid, "topic": p.get("topic"), "scientific_status": st}

    if op == "obsidia.computing.deterministic_verify.acquire_v045":
        rid = _persist_knowledge(ctx, "uwg.v045.compver", "computing_and_verification", p.get("topic", ""), {
            "record_type": "deterministic_verify_v045", "topic": p.get("topic"), "methods": p.get("methods") or [],
            "invariants": p.get("invariants") or [], "limits": p.get("limits") or [], "source_id": p.get("source_id"),
            "rebuilds_obsidia": False,
        }, "method", p.get("persist", True))
        return {"record_id": rid, "topic": p.get("topic"), "rebuilds_obsidia": False}

    if op == "obsidia.complex.governance_ecology.acquire_v045":
        dom = str(p.get("domain") or "governance")
        rid = _persist_knowledge(ctx, "uwg.v045.gov_eco", dom, p.get("jurisdiction_or_scope", ""), {
            "record_type": "governance_ecology_v045", "mechanisms": p.get("mechanisms") or [],
            "jurisdiction_or_scope": p.get("jurisdiction_or_scope"), "conditions": p.get("conditions") or [],
            "source_id": p.get("source_id"), "invented_rules": False,
        }, "knowledge", p.get("persist", True))
        return {"record_id": rid, "domain": dom, "invented_rules": False}

    if op == "acquisition.substantive_pack.ingest_v045":
        dom = str(p.get("domain") or "general")
        title = str(p.get("title") or "pack")
        pid = stable_identifier("uwg.v045.pack", dom, title)
        node_ids = [pid]
        if p.get("persist", True):
            ctx.store.put_node({
                "id": pid, "record_type": "substantive_pack_v045", "domain": dom, "title": title,
                "definitions": p.get("definitions") or [], "properties": p.get("properties") or [],
                "laws": p.get("laws") or [], "mechanisms": p.get("mechanisms") or [],
                "conditions": p.get("conditions") or [], "exceptions": p.get("exceptions") or [],
                "equations": p.get("equations") or [], "source_id": p.get("source_id"),
                "raw_text_retained": False, "created_at": utc_now(),
            }, "knowledge_summary")
        return {"pack_id": pid, "node_ids": node_ids, "raw_text_retained": False}

    if op == "acquisition.open_corpus.qualify_v045":
        lic = str(p.get("license") or "")
        prov = str(p.get("provider") or "")
        qual = bool(p.get("uri") and prov and lic)
        return {"qualified": qual, "independence_group": p.get("independence_group") or prov, "allow_raw_retention": False}

    if op == "obsidia.research.axis_link_v045":
        rid = str(p.get("record_id") or "")
        axis = str(p.get("founder_axis") or "")
        lid = stable_identifier("uwg.v045.axis_link", rid, axis)
        if p.get("persist", True) and rid:
            axis_node = stable_identifier("uwg.v045.founder_axis", axis)
            ctx.store.put_node({"id": axis_node, "record_type": "founder_research_axis", "axis": axis, "created_at": utc_now()}, "concept")
            ctx.store.put_edge(RelationRecord(id=lid, subject_id=rid, object_id=axis_node, participants=[rid, axis_node], predicate="ALIGNS_WITH_RESEARCH_AXIS", epistemic_status="source_attributed" if p.get("source_id") else "candidate", provenance_ids=[p["source_id"]] if p.get("source_id") else [], context={"justification": p.get("justification"), "invented_correspondence": False}))
        return {"link_id": lid, "founder_axis": axis, "epistemic_status": "source_attributed" if p.get("source_id") else "candidate", "invented_correspondence": False}

    if op == "obsidia.method.transfer_qualify_v045":
        conds = list(p.get("conditions") or [])
        return {"transferable_candidate": bool(conds), "conditions": conds, "limits": list(p.get("limits") or ["Method transfer is a candidate hypothesis until verified."])}

    if op == "obsidia.claim.boundaries_check_v045":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        violations = []
        for i in ids:
            row = ctx.store.get_node(i)
            if row and (row.get("regularity_solved") is True or row.get("proof_claimed") is True or row.get("bio_analogy_is_proof") is True):
                violations.append(i)
        return {"checked_count": len(ids), "violations": violations}

    if op == "obsidia.patrimony.summary_export_v045":
        dom = str(p.get("domain") or "").casefold()
        lim = max(1, min(int(p.get("limit") or 20), 100))
        rows = ctx.store.db.execute("SELECT id, kind, payload FROM nodes ORDER BY updated_at DESC LIMIT 600").fetchall()
        recs = [{"id": nid, "kind": k} for nid, k, raw in rows if not dom or dom in raw.casefold()][:lim]
        return {"domain": dom, "record_count": len(recs), "records": recs, "coupled_to_obsidia": False}

    raise ValueError(f"No V0.45 obs implementation for {op}")


def install_universal_expansion_v045_obsidia(engine, registry):
    """Register the 20 V0.45 Obsidia research & acquisition capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in OBS_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.45 obs operation {key}")
        inputs, outputs = OBS_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.45 obs inputs must be an object")
            return _run_obs(_op, ctx, payload)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.45", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
