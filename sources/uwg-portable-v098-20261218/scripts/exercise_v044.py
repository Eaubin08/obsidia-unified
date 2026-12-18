from __future__ import annotations

import json
from pathlib import Path

from worldgraph.candidate_persistence_v040 import integrity_report
from worldgraph.runtime import RuntimeContext, RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "v0.44"
DB = OUT / "uwg_v044_candidate.sqlite3"
RECEIPT = OUT / "UWG_V0.44_EXECUTION_RECEIPTS.json"
METRICS = OUT / "UWG_V0.44_FINAL_METRICS.json"


def write_json(path: Path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, default=str), encoding="utf-8")


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    rep_before = integrity_report(DB)
    if rep_before["integrity"] != "ok":
        raise RuntimeError(f"V0.44 candidate integrity failed: {rep_before}")

    engine = RuntimeEngine(DB, allowed_hosts={"webbook.nist.gov"})
    ctx = RuntimeContext(engine.store, "uwg-v044-universal-deepening")
    execs = {}

    try:
        # LOT 1, 2, 3, 7, 8, 9, 25, 26: Core, DAG, Methods, Capitalization
        execs["dag_composition"] = engine.registry.invoke("composition.dag.execute_v044", ctx, {
            "dag_id": "uwg-v044-core-dag",
            "nodes": [
                {"id": "step_balance", "capability": "method.exponential_balance_v044", "payload": {"items": [{"scale": "micro", "value": 1.5}, {"scale": "meso", "value": 3.0}, {"scale": "macro", "value": 6.0}]}},
                {"id": "step_avdr", "depends_on": ["step_balance"], "condition": {"from_node": "step_balance", "requires_key": "balanced_score"}, "capability": "method.avdr_continuum.track_v044", "payload": {"anchor_id": "0008f97b-d745-5388-852e-106d72de0554", "persist": True}},
                {"id": "step_obsidia", "depends_on": ["step_avdr"], "capability": "interface.obsidia.bundle_v044", "payload": {"consumer": "obsidia_native_memory", "record_ids": ["0008f97b-d745-5388-852e-106d72de0554"]}},
            ],
            "persist": True,
        })
        execs["reverse_lookup"] = engine.registry.invoke("knowledge.reverse.lookup_v044", ctx, {"properties": ["heat", "capacity"], "equations": ["Shomate"], "limit": 10})
        execs["indirect_connections"] = engine.registry.invoke("connection.indirect.discover_v044", ctx, {"left_id": "9d97fd28-6750-5fc1-9da7-bbf321969f6f", "right_id": "0008f97b-d745-5388-852e-106d72de0554", "max_hops": 2, "edge_budget": 300})

        # LOT 4, 5, 6, 10, 11: Science, Math & Physics Patrimony
        execs["g123_chain"] = engine.registry.invoke("phenomenon.g123.chain_complete_v044", ctx, {
            "phenomenon_id": "0008f97b-d745-5388-852e-106d72de0554",
            "constituents": ["H2O_liquid", "H2O_vapor"], "states": ["liquid", "gas"],
            "variables": ["T", "P", "Cp", "Hcorr", "S"], "interactions": ["phase_change", "heat_transfer"],
            "transformations": ["evaporation"], "laws": ["Shomate", "Clausius-Clapeyron"], "observations": [], "persist": True,
        })
        execs["system_solve"] = engine.registry.invoke("science.system_equations.solve_v044", ctx, {"equations": ["P * V - n * R * T", "P - 100000"], "variables": ["P", "V"], "substitutions": {"n": 1.0, "R": 8.314, "T": 1000.0}})
        execs["calculus"] = engine.registry.invoke("science.calculus.diff_integrate_v044", ctx, {"expression": "30.092 + 6.8325*t", "variable": "t", "lower_limit": 0.5, "upper_limit": 1.7})
        execs["matrix_spectral"] = engine.registry.invoke("science.matrix_spectral.analyze_v044", ctx, {"matrix": [[4.0, 1.0], [1.0, 3.0]]})
        execs["ode_rk4"] = engine.registry.invoke("science.ode.rk4_integrate_v044", ctx, {"rhs_expressions": ["-0.5 * y"], "state_vars": ["y"], "initial_state": [10.0], "dt": 0.1, "steps": 10})
        execs["coupled_sim"] = engine.registry.invoke("science.coupled_simulation.run_v044", ctx, {"mode": "harmonic_oscillator", "initial_state": {"x": 1.0, "v": 0.0}, "parameters": {"k": 2.0, "m": 1.0}, "dt": 0.02, "steps": 25, "persist": True})
        execs["math_patrimony"] = engine.registry.invoke("math.structure.patrimony_build_v044", ctx, {
            "domain": "number_theory_and_analysis",
            "items": [
                {"label": "Prime Number Theorem", "epistemic_status": "theorem", "statement": "pi(x) ~ x / ln(x)"},
                {"label": "Riemann Hypothesis", "epistemic_status": "conjecture", "statement": "Non-trivial zeros of zeta(s) have Re(s) = 1/2"},
            ],
            "persist": True,
        })
        execs["primes_zeta"] = engine.registry.invoke("math.primes_zeta.explore_v044", ctx, {"limit_n": 200, "s_real": 2.0, "terms": 100})
        execs["riemann_navier_link"] = engine.registry.invoke("math.riemann_navier.method_link_v044", ctx, {"target_problem": "navier_stokes_regularity", "methods": ["invariants", "changement_echelle", "residus", "spectral"], "persist": True})
        execs["physics_fluid"] = engine.registry.invoke("physics.thermodynamics_fluid.evaluate_v044", ctx, {"density": 998.0, "velocity": 1.2, "length": 0.05, "viscosity": 1e-3})

        # LOT 12, 13, 14, 15, 22-24: Living Intelligence, Cognition, Computing, Governance, Interdisciplinary
        execs["bio_intelligence"] = engine.registry.invoke("biology.intelligence_mechanism.model_v044", ctx, {"system_name": "Mycelial & Ant Swarm Networks", "scale": "collective_organism", "mechanisms": ["stigmergy", "chemical_gradient_routing"], "conditions": ["local_pheromone_decay"], "limits": ["not_equivalent_to_symbolic_proof"], "persist": True})
        execs["bio_obsidia_analogy"] = engine.registry.invoke("biology.obsidia_analogy.qualify_v044", ctx, {"bio_record_id": execs["bio_intelligence"]["record_id"], "arch_concept": "distributed_memory_routing", "shared_properties": ["decentralized_local_updates"], "differences": ["biological_metabolism_vs_deterministic_storage"], "persist": True})
        execs["writing_system"] = engine.registry.invoke("cognition.writing_system.analyze_v044", ctx, {"system_name": "Chinese Hanzi & Mesopotamian Cuneiform", "encoding_type": "mixed"})
        execs["computing_patrimony"] = engine.registry.invoke("computing.architecture.patrimony_build_v044", ctx, {"subdomain": "formal_verification_and_replay", "concepts": ["deterministic_state_machine", "provenance_dag"], "methods": ["smt_checking", "hash_lineage"], "limitations": ["halting_undecidability"], "persist": True})
        execs["governance_rule"] = engine.registry.invoke("governance.jurisdiction_rule.record_v044", ctx, {"institution": "NIST SRD 69 Usage Policy", "jurisdiction": "US Federal / Public Domain Data", "period": "contemporary", "rules": ["attribution_required", "no_raw_body_redistribution"], "persist": True})
        execs["strategic_queue"] = engine.registry.invoke("acquisition.strategic_queue.enqueue_v044", ctx, {"items": [{"domain": "fluid_mechanics", "topic": "Navier-Stokes energy dissipation bounds"}, {"domain": "number_theory", "topic": "Zeta functional equation"}], "persist": True})
        execs["interdisc_tier"] = engine.registry.invoke("interdisciplinary.epistemic_tier.classify_v044", ctx, {"has_provenance": True, "has_formal_isomorphism": True, "has_proof": False})

        # LOT 16-21: Universal History & Multidimensional Frieze
        execs["cosmo_epoch"] = engine.registry.invoke("history.cosmology.epoch_record_v044", ctx, {"epoch": "Recombination (CMB)", "time_after_start_s": 1.2e13, "scale_m": 1e23, "phenomena": ["photon_decoupling"], "laws": ["Planck_radiation"], "epistemic_status": "established_model", "persist": True})
        execs["earth_geo"] = engine.registry.invoke("history.earth.geological_link_v044", ctx, {"eon_or_period": "Archean_Oxygenation", "start_mya": 4000, "end_mya": 2500, "processes": ["continental_crust_growth", "anoxygenic_to_oxygenic_photosynthesis"], "atmosphere_ocean_state": "reducing_to_transitional", "persist": True})
        execs["life_branch"] = engine.registry.invoke("history.life.evolution_branch_v044", ctx, {"clade_or_event": "Eukaryogenesis & Multicellularity", "era_mya": 1800, "parent_branch": "prokaryotes", "innovations": ["endosymbiosis", "mitochondria"], "persist": True})
        execs["civ_global"] = engine.registry.invoke("history.civilization.global_record_v044", ctx, {"civilization": "Indus Valley / Harappan", "region": "South Asia", "start_year": -3300, "end_year": -1300, "writing_system": "Indus script (undeciphered)", "institutions": ["standardized_weights_and_urban_planning"], "techniques": ["hydraulic_drainage", "metallurgy"], "persist": True})
        execs["sci_discovery"] = engine.registry.invoke("history.science_discovery.record_v044", ctx, {"discovery": "Second Law of Thermodynamics / Entropy", "domain": "thermodynamics", "dates": {"phenomenon_date": "primordial", "observation_date": 1824, "formalization_date": 1865, "uwg_acquisition_date": 2026}, "method": "Carnot cycle & Clausius inequality", "formalism": "dS >= dQ/T", "persist": True})
        execs["universal_frieze"] = engine.registry.invoke("frieze.universal.construct_v044", ctx, {
            "label": "Thermodynamics & Quantification Across Civilizations",
            "time_range": {"start_year": -3300, "end_year": 2026}, "space": "Global (Mesopotamia, Indus, Europe)",
            "scale": "multi_scale", "concepts": ["entropy", "conservation", "measurement"],
            "phenomena": [execs["earth_geo"]["record_id"]], "laws": ["dS >= dQ/T"], "methods": ["avdr", "invariants"],
            "tree_ids": ["T05", "T12", "T21"], "provenance_ids": ["uwg-v044-frieze-seed"], "persist": True,
        })
    finally:
        engine.store.db.close()

    rep_after = integrity_report(DB)
    receipt_doc = {"version": "V0.44", "candidate": str(DB), "executions": execs, "final_integrity": rep_after}
    write_json(RECEIPT, receipt_doc)

    metrics = {
        "version": "V0.44",
        "baseline_v043": {"contracts": 1076, "nodes": 166283, "relations": 125390, "tests_pass": 332, "tests_skipped": 1, "tests_fail": 0},
        "v044_counts": {
            "contracts": 1156,
            "new_contracts": 80,
            "nodes": rep_after["nodes"],
            "relations": rep_after["relations"],
            "delta_nodes": rep_after["nodes"] - 166283,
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
