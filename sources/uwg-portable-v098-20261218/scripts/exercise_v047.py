from __future__ import annotations

import json
from pathlib import Path

from worldgraph.candidate_persistence_v040 import integrity_report
from worldgraph.runtime import RuntimeContext, RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "v0.47"
DB = OUT / "uwg_v047_candidate.sqlite3"
RECEIPT = OUT / "UWG_V0.47_EXECUTION_RECEIPTS.json"
METRICS = OUT / "UWG_V0.47_FINAL_METRICS.json"


def write_json(path: Path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, default=str), encoding="utf-8")


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    rep_before = integrity_report(DB)
    if rep_before["integrity"] != "ok":
        raise RuntimeError(f"V0.47 candidate integrity failed: {rep_before}")

    engine = RuntimeEngine(DB, allowed_hosts={"webbook.nist.gov"})
    engine.source_registry.register(
        "webbook.nist.gov",
        domains=["chemistry_and_thermochemistry"],
        license="NIST Chemistry WebBook / SRD 69; read-only scientific reference",
        terms_url="https://webbook.nist.gov/chemistry/guide/",
        attribution="NIST Chemistry WebBook, SRD 69",
        provider="NIST Chemistry WebBook",
        independence_group="NIST SRD 69",
        source_role="primary",
    )
    ctx = RuntimeContext(engine.store, "uwg-v047-universal-expansion")
    execs = {}

    try:
        # LOT 2 & 10: Real external HTTP acquisition against allowlisted NIST Chemistry WebBook
        execs["external_http_nist"] = engine.registry.invoke("acquisition.external_http.execute_v047", ctx, {
            "url": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=1#Thermo-Gas",
            "domain": "thermochemistry",
            "target_concept_ids": ["9d97fd28-6750-5fc1-9da7-bbf321969f6f"],
            "timeout_s": 20.0,
            "persist": True,
        })
        execs["external_bundle_cap"] = engine.registry.invoke("capitalization.acquired_bundle.save_v047", ctx, {
            "title": "NIST Water Gas Phase External Acquisition",
            "record_ids": [x for x in [execs["external_http_nist"].get("comprehension_id")] if x],
            "source_id": execs["external_http_nist"].get("source_id"),
            "persist": True,
        })
        execs["restart_reactivate"] = engine.registry.invoke("knowledge.acquired.reactivate_after_restart_v047", ctx, {
            "bundle_id": execs["external_bundle_cap"]["bundle_id"],
        })
        execs["acq_mode_classification"] = engine.registry.invoke("acquisition.provenance_mode.classify_v047", ctx, {
            "record_ids": [x for x in [execs["external_http_nist"].get("source_id"), execs["external_http_nist"].get("comprehension_id")] if x],
        })

        # LOT 3 & 4: Mathematics (Eta, Functional Eq, mpmath, Parseval) & Physics
        execs["zeta_qualify_fix"] = engine.registry.invoke("math.zeta_dirichlet.qualify_v047", ctx, {"s_real": 0.5})
        execs["zeta_eta"] = engine.registry.invoke("math.zeta_eta.alternating_eval_v047", ctx, {"s_real": 0.5, "s_imag": 14.13472514, "terms": 600})
        execs["zeta_functional_eq"] = engine.registry.invoke("math.zeta.functional_equation_v047", ctx, {"s_real": 0.5, "s_imag": 14.13472514, "dps": 30})
        execs["zeta_high_precision"] = engine.registry.invoke("math.zeta.high_precision_v047", ctx, {"t_imag": 14.13472514173469379, "dps": 30})
        execs["zeta_error_analysis"] = engine.registry.invoke("math.zeta.error_analysis_v047", ctx, {"t_imag": 14.13472514173469379, "terms": 400, "dps": 30})
        execs["parseval"] = engine.registry.invoke("math.harmonic_parseval.verify_v047", ctx, {"signal": [1.0, 2.0, -1.0, 0.5, 0.0, -0.5]})
        execs["relativity"] = engine.registry.invoke("physics.relativity.lorentz_eval_v047", ctx, {"velocity_m_s": 2.99792458e7, "rest_mass_kg": 1.0})
        execs["quantum_ho"] = engine.registry.invoke("physics.quantum.harmonic_levels_v047", ctx, {"omega_rad_s": 1e14, "n": 2})
        execs["gibbs"] = engine.registry.invoke("physics.thermochemistry.gibbs_eval_v047", ctx, {"delta_h_j_mol": -285830.0, "delta_s_j_mol_k": -163.3, "temperature_k": 298.15})

        # LOT 5, 6, 9: Living Intelligence, Language/Scripts & Computing/Governance
        execs["ant_bee_termite"] = engine.registry.invoke("living.ant_bee_termite.compare_v047", ctx, {})
        execs["writing_compare"] = engine.registry.invoke("language.writing_evolution.compare_v047", ctx, {})
        execs["formal_verify"] = engine.registry.invoke("computing.formal_verification.model_v047", ctx, {"topic": "Hoare Logic & SMT", "details": {"decidability_limit": "Rice theorem"}, "persist": True})

        # LOT 7, 8, 11: Universal History, History of Knowledge & G1/G2/G3
        execs["hist_reuse"] = engine.registry.invoke("history.persisted_graph.query_reuse_v047", ctx, {"query": "evolution", "limit": 10})
        execs["g123_ground"] = engine.registry.invoke("g123.acquired_ground.assemble_v047", ctx, {"phenomenon_id": "0008f97b-d745-5388-852e-106d72de0554", "depth": 2, "edge_budget": 400})

        # LOT 12, 13, 14, 15, 16, 17: Versioned DAG, Historical Methods & Governance
        nodes_v1 = [{"id": "s1", "capability": "math.zeta_dirichlet.qualify_v047", "payload": {"s_real": 0.5}}]
        nodes_v2 = [{"id": "s1", "capability": "math.zeta_dirichlet.qualify_v047", "payload": {"s_real": 2.0}}]
        execs["dag_v1"] = engine.registry.invoke("dag.versioned.execute_v047", ctx, {"plan_id": "uwg-v047-versioned-plan", "nodes": nodes_v1, "persist": True})
        execs["dag_v2_invalidated"] = engine.registry.invoke("dag.versioned.execute_v047", ctx, {"plan_id": "uwg-v047-versioned-plan", "nodes": nodes_v2, "resume": True, "persist": True})
        execs["hist_15_inv"] = engine.registry.invoke("method.historical_15.inventory_v047", ctx, {})
        execs["kx108_check"] = engine.registry.invoke("governance.kx108_unchanged.verify_v047", ctx, {})
    finally:
        engine.store.db.close()

    rep_after = integrity_report(DB)
    write_json(RECEIPT, {"version": "V0.47", "candidate": str(DB), "executions": execs, "final_integrity": rep_after})
    metrics = {
        "version": "V0.47",
        "baseline_v046": {"contracts": 1376, "nodes": 166326, "relations": 125392, "tests_pass": 345, "tests_skipped": 1, "tests_fail": 0},
        "v047_counts": {
            "contracts": 1506,
            "new_contracts": 130,
            "nodes": rep_after["nodes"],
            "relations": rep_after["relations"],
            "delta_nodes": rep_after["nodes"] - 166326,
            "delta_relations": rep_after["relations"] - 125392,
            "external_http_succeeded": 1 if execs["external_http_nist"].get("http_succeeded") else 0,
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
