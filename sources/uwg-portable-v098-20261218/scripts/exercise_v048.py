from __future__ import annotations

import json
from pathlib import Path

from worldgraph.candidate_persistence_v040 import integrity_report
from worldgraph.runtime import RuntimeContext, RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "v0.48"
DB = OUT / "uwg_v048_candidate.sqlite3"
RECEIPT = OUT / "UWG_V0.48_EXECUTION_RECEIPTS.json"
METRICS = OUT / "UWG_V0.48_FINAL_METRICS.json"


def write_json(path: Path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, default=str), encoding="utf-8")


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    rep_before = integrity_report(DB)
    if rep_before["integrity"] != "ok":
        raise RuntimeError(f"V0.48 candidate integrity failed: {rep_before}")

    hosts = {"webbook.nist.gov", "api.crossref.org", "en.wikipedia.org", "export.arxiv.org", "dlmf.nist.gov", "api.gbif.org"}
    engine = RuntimeEngine(DB, allowed_hosts=hosts)
    for h, dom, lic in [
        ("webbook.nist.gov", "thermochemistry", "NIST SRD 69"),
        ("api.crossref.org", "scientific_literature", "Crossref Open Metadata API"),
        ("en.wikipedia.org", "general_encyclopedic", "CC BY-SA 4.0"),
        ("export.arxiv.org", "mathematics_and_physics", "arXiv Open Access Metadata"),
        ("dlmf.nist.gov", "special_functions_zeta", "NIST DLMF Public Domain"),
        ("api.gbif.org", "biodiversity_and_living", "GBIF Open Data API"),
    ]:
        engine.source_registry.register(h, domains=[dom], license=lic, attribution=h, provider=h, independence_group=h, source_role="primary")

    ctx = RuntimeContext(engine.store, "uwg-v048-universal-patrimony")
    execs = {}

    try:
        # LOT 2 & 10: Multi-provider external HTTP acquisitions (HTML, JSON, XML)
        execs["multi_provider_acq"] = engine.registry.invoke("acquisition.multi_provider.execute_v048", ctx, {
            "targets": [
                {"url": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=1#Thermo-Gas", "domain": "thermochemistry", "format": "html", "timeout_s": 15},
                {"url": "https://dlmf.nist.gov/25.2", "domain": "zeta_function", "format": "html", "timeout_s": 15},
                {"url": "https://en.wikipedia.org/api/rest_v1/page/summary/Navier%E2%80%93Stokes_equations", "domain": "fluid_mechanics", "format": "json", "timeout_s": 15},
                {"url": "https://api.crossref.org/works?query=riemann+zeta+function&rows=2", "domain": "mathematics", "format": "json", "timeout_s": 15},
                {"url": "https://export.arxiv.org/api/query?search_query=all:navier+stokes&max_results=2", "domain": "fluid_mechanics", "format": "xml", "timeout_s": 15},
                {"url": "https://api.gbif.org/v1/species/match?name=Apis+mellifera", "domain": "biological_evolution", "format": "json", "timeout_s": 15},
            ],
            "persist": True,
        })
        src_ids = [r["source_id"] for r in execs["multi_provider_acq"]["results"] if r.get("http_succeeded") and r.get("source_id")]
        execs["volume_metrics"] = engine.registry.invoke("acquisition.volume_metrics.report_v048", ctx, {"record_ids": src_ids})

        # LOT 3 & 4: Math (L-functions, Laplace, Symmetry) & Physics (Navier-Stokes enstrophy, Schwarzschild, 5-way epistemic)
        execs["dirichlet_l"] = engine.registry.invoke("math.dirichlet_l_function.eval_v048", ctx, {"s_real": 2.0, "s_imag": 0.0, "mod_q": 4, "dps": 25})
        execs["laplace"] = engine.registry.invoke("math.integral_transform.laplace_v048", ctx, {"expression": "exp(-3*t)", "t_var": "t", "s_var": "s"})
        execs["symmetry"] = engine.registry.invoke("math.symmetries_invariants.check_v048", ctx, {"expression": "cos(x)", "var": "x", "transform_expr": "-x"})
        execs["ns_enstrophy"] = engine.registry.invoke("physics.navier_stokes.enstrophy_budget_v048", ctx, {"nu": 1e-6, "epsilon_dissipation": 1e-3, "u_rms": 1.0, "L": 0.1})
        execs["schwarzschild"] = engine.registry.invoke("physics.relativity.schwarzschild_v048", ctx, {"mass_kg": 1.9885e30, "radius_m": 6.9634e8})
        execs["epistemic_5way"] = engine.registry.invoke("physics.epistemic_five_way.classify_v048", ctx, {"has_allowed_source": True})

        # LOT 5, 6, 9: Living Swarm, Chinese 6-script & 8-stage symbol chain
        execs["swarm_sim"] = engine.registry.invoke("living.swarm_allocation.simulate_v048", ctx, {"pheromone_init": 1.0, "evaporation_rate": 0.15, "reinforcement": 0.3, "steps": 15})
        execs["chinese_6"] = engine.registry.invoke("language.chinese_six_scripts.analyze_v048", ctx, {"character": "河", "liu_shu_category": "phono_semantic", "semantic_radical": "氵", "phonetic_component": "可", "meaning": "river", "persist": True})
        execs["symbol_8"] = engine.registry.invoke("symbol.eight_stage_chain.link_v048", ctx, {"symbol": "河", "meaning": "river", "context": "Classical Chinese", "concept": "watercourse", "structure": "氵+可", "representation": "phono_semantic", "transformation": "oracle_to_kaishu", "knowledge": "hydrology", "persist": True})

        # LOT 7, 8, 11: History & G1/G2/G3
        execs["hist_extend"] = engine.registry.invoke("history.existing_graph.extend_v048", ctx, {"query": "evolution", "limit": 10})
        execs["g3_gate"] = engine.registry.invoke("g123.strict_tier_gate.verify_v048", ctx, {"model_id": "missing-model"})

        # LOT 12-17: Input-versioned DAG & Governance
        n1 = [{"id": "s1", "capability": "physics.epistemic_five_way.classify_v048", "payload": {"is_simulation": True}}]
        n2 = [{"id": "s1", "capability": "physics.epistemic_five_way.classify_v048", "payload": {"is_observation": True}}]
        execs["dag_v1"] = engine.registry.invoke("dag.input_versioned.execute_v048", ctx, {"plan_id": "uwg-v048-input-ver-dag", "nodes": n1, "persist": True})
        execs["dag_v2_invalidated"] = engine.registry.invoke("dag.input_versioned.execute_v048", ctx, {"plan_id": "uwg-v048-input-ver-dag", "nodes": n2, "resume": True, "persist": True})
        execs["v048_invariants"] = engine.registry.invoke("governance.v048_invariants.verify_v048", ctx, {})
    finally:
        engine.store.db.close()

    rep_after = integrity_report(DB)
    write_json(RECEIPT, {"version": "V0.48", "candidate": str(DB), "executions": execs, "final_integrity": rep_after})
    mp_res = execs["multi_provider_acq"]
    metrics = {
        "version": "V0.48",
        "baseline_v047": {"contracts": 1506, "nodes": 166352, "relations": 125395, "tests_pass": 349, "tests_skipped": 1, "tests_fail": 0},
        "v048_counts": {
            "contracts": 1646,
            "new_contracts": 140,
            "nodes": rep_after["nodes"],
            "relations": rep_after["relations"],
            "delta_nodes": rep_after["nodes"] - 166352,
            "delta_relations": rep_after["relations"] - 125395,
            "external_http_attempted": mp_res["attempted"],
            "external_http_succeeded": mp_res["http_succeeded"],
            "providers_exploited": mp_res["providers_exploited"],
            "interpreted_chars": mp_res["interpreted_chars"],
            "knowledge_constructed_from_http": mp_res["knowledge_constructed"],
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
