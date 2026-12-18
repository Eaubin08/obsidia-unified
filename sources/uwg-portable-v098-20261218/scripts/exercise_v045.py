from __future__ import annotations

import json
from pathlib import Path

from worldgraph.candidate_persistence_v040 import integrity_report
from worldgraph.runtime import RuntimeContext, RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "v0.45"
DB = OUT / "uwg_v045_candidate.sqlite3"
RECEIPT = OUT / "UWG_V0.45_EXECUTION_RECEIPTS.json"
METRICS = OUT / "UWG_V0.45_FINAL_METRICS.json"


def write_json(path: Path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, default=str), encoding="utf-8")


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    rep_before = integrity_report(DB)
    if rep_before["integrity"] != "ok":
        raise RuntimeError(f"V0.45 candidate integrity failed: {rep_before}")

    engine = RuntimeEngine(DB, allowed_hosts={"webbook.nist.gov"})
    ctx = RuntimeContext(engine.store, "uwg-v045-world-knowledge-expansion")
    execs = {}

    try:
        # 1. Obsidia Research & Substantive Acquisitions (Section 3 & 6)
        execs["complex_analysis"] = engine.registry.invoke("obsidia.math.complex_analysis.acquire_v045", ctx, {
            "topic": "Cauchy-Riemann & Analytic Continuation",
            "definitions": ["Holomorphic function on open subset U of C", "Analytic continuation along a path"],
            "theorems": ["Cauchy Integral Theorem", "Identity Theorem"],
            "conditions": ["Function is complex-differentiable on simply connected domain"],
            "exceptions": ["Branch cuts and isolated poles/essential singularities"],
            "equations": ["du/dx = dv/dy", "du/dy = -dv/dx", "oint_gamma f(z) dz = 0"],
            "source_id": "uwg-v045-math-patrimony", "persist": True,
        })
        execs["zeta_eval"] = engine.registry.invoke("obsidia.math.zeta_functional.evaluate_v045", ctx, {"s_real": 2.0, "s_imag": 0.0, "terms": 200, "prime_limit": 100})
        execs["functional_analysis"] = engine.registry.invoke("obsidia.math.functional_analysis.acquire_v045", ctx, {
            "space_or_operator": "Sobolev Space H^k & Self-Adjoint Operators",
            "definitions": ["Complete normed space of functions with weak derivatives in L^2"],
            "properties": ["Hilbert space structure", "Real spectrum for self-adjoint operators"],
            "conditions": ["Domain boundary regularity"], "exceptions": ["Unbounded operators require dense domain"],
            "source_id": "uwg-v045-math-patrimony", "persist": True,
        })
        execs["navier_stokes_terms"] = engine.registry.invoke("obsidia.physics.navier_stokes.terms_v045", ctx, {"rho": 998.0, "mu": 1e-3, "u_scale": 0.5, "L_scale": 0.1, "dp_dx": 25.0})
        execs["topology_geom"] = engine.registry.invoke("obsidia.math.topology_geometry.acquire_v045", ctx, {
            "concept": "Riemannian Manifold & Euler Characteristic",
            "invariants": ["Euler characteristic chi", "Betti numbers", "Gaussian curvature"],
            "definitions": ["Smooth manifold equipped with positive-definite metric tensor"],
            "conditions": ["Compact orientable surface without boundary"], "source_id": "uwg-v045-math-patrimony", "persist": True,
        })
        execs["fractal_dim"] = engine.registry.invoke("obsidia.math.fractal_dimension.compute_v045", ctx, {"scales": [1.0, 0.5, 0.25, 0.125], "counts": [1.0, 3.0, 9.0, 27.0]})
        execs["info_entropy"] = engine.registry.invoke("obsidia.physics.information_entropy.compute_v045", ctx, {"probabilities": [0.25, 0.25, 0.25, 0.25], "q_probabilities": [0.5, 0.25, 0.125, 0.125], "base": 2.0})
        execs["bio_memory"] = engine.registry.invoke("obsidia.bio.memory_types.acquire_v045", ctx, {
            "memory_type": "Associative, Procedural & Spatial Consolidation",
            "mechanisms": ["Long-term potentiation (LTP)", "Hippocampal-neocortical replay", "Basal ganglia procedural chunking"],
            "substrates": ["Synaptic weights", "Neural ensembles"], "conditions": ["Repetition / sleep consolidation"],
            "limits": ["Biological plasticity is metabolic and stochastic, not bit-exact RAM"], "source_id": "uwg-v045-bio-patrimony", "persist": True,
        })
        execs["swarm_model"] = engine.registry.invoke("obsidia.bio.swarm_selforg.model_v045", ctx, {
            "species_or_system": "Ant Trail & Honeybee Quorum Sensing",
            "mechanisms": ["Pheromone evaporation & reinforcement", "Waggle dance recruitment"],
            "local_rules": ["Follow gradient with stochastic exploration"], "emergent_property": "Shortest-path selection",
            "limits": ["Analogy only; not a computational proof"], "persist": True,
        })
        execs["axis_link_math"] = engine.registry.invoke("obsidia.research.axis_link_v045", ctx, {
            "record_id": execs["complex_analysis"]["record_id"], "founder_axis": "Riemann Zeta & Complex Analysis",
            "justification": "Analytic continuation and contour residues are foundational prerequisites", "source_id": "uwg-v045-math-patrimony", "persist": True,
        })

        # 2. Universal World History & History of Knowledge (Section 4 & 5)
        execs["cosmo_struct"] = engine.registry.invoke("history.cosmos.structure_formation_v045", ctx, {
            "epoch": "Recombination to First Galaxies", "mechanisms": ["Jeans gravitational instability", "Baryon acoustic oscillations", "Radiative cooling"],
            "scales": ["1e21 m - 1e24 m"], "competing_models": ["Lambda-CDM", "Modified Newtonian Dynamics (MOND)"],
            "uncertainties": ["Dark matter particle nature", "Early JWST massive galaxy formation rates"], "persist": True,
        })
        execs["earth_oa"] = engine.registry.invoke("history.earth.oceans_atmosphere_v045", ctx, {
            "stage": "Great Oxidation Event", "era_mya": 2400, "mechanisms": ["Cyanobacterial oxygenic photosynthesis", "Banded iron sink saturation"],
            "chemical_species": ["O2", "Fe2+", "CH4", "CO2"], "uncertainties": ["Exact timing of oxygen whiffs"], "persist": True,
        })
        execs["civ_trade"] = engine.registry.invoke("history.civilizations.institutions_trade_v045", ctx, {
            "civilization": "Abbasid House of Wisdom & Silk Road", "region": "West/Central Asia", "period": "8th-13th century CE",
            "institutions": ["Translation movement", "Observatories", "Paper mills"],
            "trade_links": ["Baghdad-Samarkand-Chang'an"], "transformations": ["Synthesis of Greek, Indian, and Persian mathematics (al-jabr)"], "persist": True,
        })
        execs["know_hist_chain"] = engine.registry.invoke("history.knowledge.problem_to_revision_v045", ctx, {
            "title": "From Heat Engines to Statistical Entropy", "domain": "thermodynamics",
            "initial_problem": "Maximize mechanical work from steam engines", "observations": ["Carnot efficiency depends only on T_hot and T_cold"],
            "hypotheses": ["Caloric conservation (falsified)", "Energy conservation + entropy increase"],
            "concepts": ["Reversible cycle", "Entropy S", "Microstates Omega"], "methods": ["Thermodynamic cycle analysis", "Statistical ensemble"],
            "instruments": ["Calorimeter", "Thermometer"], "formalisms": ["dS >= dQ/T", "S = k_B ln(Omega)"],
            "proofs": ["Clausius theorem"], "discoveries": ["Second Law of Thermodynamics"],
            "applications": ["Chemical equilibrium", "Information theory"], "revisions": ["Boltzmann statistical mechanics", "Shannon entropy"], "persist": True,
        })
        execs["seven_temp"] = engine.registry.invoke("history.knowledge.seven_temporalities_v045", ctx, {
            "subject": "Navier-Stokes Equations", "phenomenon_date": "primordial", "observation_date": 1738,
            "description_date": 1822, "formalization_date": 1845, "confirmation_date": 1883,
            "revision_date": 1934, "uwg_acquisition_date": 2026, "persist": True,
        })
        execs["frieze_t34"] = engine.registry.invoke("history.frieze.tree34_populate_v045", ctx, {
            "label": "Fluid Mechanics & Mathematical Formalization", "time_range": {"start": 1738, "end": 2026},
            "tree_ids": ["T04", "T11", "T21"], "dimensions": ["objectif", "lois_et_structures", "temporalite"],
            "mechanisms": ["viscous_diffusion", "nonlinear_advection"], "persist": True,
        })

        # 3. Interdisciplinary Convergence, Multi-Rep & Advanced DAG (Section 2, 7, 8, 9, 10)
        execs["four_forms"] = engine.registry.invoke("convergence.four_forms.circulate_v045", ctx, {"seed_id": "0008f97b-d745-5388-852e-106d72de0554", "depth": 2, "edge_budget": 400})
        execs["full_spectrum"] = engine.registry.invoke("multirep.full_spectrum.map_v045", ctx, {"record_id": "0008f97b-d745-5388-852e-106d72de0554", "depth": 2, "edge_budget": 400})
        execs["dag_multidomain"] = engine.registry.invoke("dag.multidomain.compose_v045", ctx, {
            "dag_id": "uwg-v045-interdisciplinary-dag",
            "nodes": [
                {"id": "v044_calc", "capability": "science.calculus.diff_integrate_v044", "payload": {"expression": "x**3", "variable": "x", "lower_limit": 0, "upper_limit": 2}},
                {"id": "v045_cond", "depends_on": ["v044_calc"], "capability": "capitalization.semantic_condense.modal_v045", "payload": {"anchor_ids": [execs["complex_analysis"]["record_id"], execs["know_hist_chain"]["chain_id"]], "persist": True}},
            ],
            "persist": True,
        })
        execs["reconstruct"] = engine.registry.invoke("capitalization.subgraph.reconstruct_v045", ctx, {"condensation_id": execs["dag_multidomain"]["intermediate_results"]["v045_cond"]["condensation_id"]})
        execs["lot27_progress"] = engine.registry.invoke("gap.lot27.progress_track_v045", ctx, {"lots_completed": [f"LOT_{i}" for i in range(1, 16)], "lots_open": [f"LOT_{i}" for i in range(16, 28)], "persist": True})
        execs["epistemic_guard"] = engine.registry.invoke("confrontation.epistemic_guard.verify_v045", ctx, {"record_ids": [execs["complex_analysis"]["record_id"], execs["swarm_model"]["model_id"]]})

        # 4. Doctrinal Fidelity, Effective Acquisition, Safe SymPy & Topological DAG (Complément V0.45)
        execs["effective_acquisition"] = engine.registry.invoke("acquisition.effective_chain.execute_v045", ctx, {
            "domain": "thermodynamics",
            "local_text": "Thermochemical heat capacity Cp = A + B*t + C*t**2 + D*t**3 + E/t**2 describes gas-phase enthalpy and entropy changes.",
            "persist": True,
        })
        execs["strategic_queue_exec"] = engine.registry.invoke("acquisition.strategic_queue.execute_v045", ctx, {"limit": 5})
        execs["method_deviation"] = engine.registry.invoke("method.historical_deviation.qualify_v045", ctx, {"method_name": "balance_exponentielle"})
        execs["g3_recover_verify"] = engine.registry.invoke("phenomenon.g123.recover_and_verify_v045", ctx, {"phenomenon_id": "0008f97b-d745-5388-852e-106d72de0554", "depth": 2, "edge_budget": 400})
        execs["safe_sympy_eval"] = engine.registry.invoke("science.safe_sympy.evaluate_v045", ctx, {"expression": "A + B*t", "variables": {"A": 30.092, "B": 6.8325, "t": 1.0}})
        execs["topo_dag"] = engine.registry.invoke("composition.dag.topological_execute_v045", ctx, {
            "dag_id": "uwg-v045-topo-doctrinal",
            "nodes": [
                {"id": "step_safe", "capability": "science.expression.safe_parse_v045", "payload": {"expression": "n * R * T / V"}},
                {"id": "step_gap", "depends_on": ["step_safe"], "capability": "knowledge.gap.effective_close_v045", "payload": {"need_id": "g3-water", "phenomenon_id": "0008f97b-d745-5388-852e-106d72de0554"}},
            ],
            "persist": True,
        })
    finally:
        engine.store.db.close()

    rep_after = integrity_report(DB)
    write_json(RECEIPT, {"version": "V0.45", "candidate": str(DB), "executions": execs, "final_integrity": rep_after})
    metrics = {
        "version": "V0.45",
        "baseline_v044": {"contracts": 1156, "nodes": 166299, "relations": 125390, "tests_pass": 336, "tests_skipped": 1, "tests_fail": 0},
        "v045_counts": {
            "contracts": 1256,
            "new_contracts": 100,
            "nodes": rep_after["nodes"],
            "relations": rep_after["relations"],
            "delta_nodes": rep_after["nodes"] - 166299,
            "delta_relations": rep_after["relations"] - 125390,
            "executed_campaign_ops": len(execs),
        },
        "status": "IMPLEMENTED_AND_EXECUTED",
        "freeze": "HOLD",
        "release": "HOLD",
    }
    write_json(METRICS, metrics)
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    run()
