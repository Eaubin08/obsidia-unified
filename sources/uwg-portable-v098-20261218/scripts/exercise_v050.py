from __future__ import annotations

import json
from pathlib import Path

from worldgraph.candidate_persistence_v040 import integrity_report
from worldgraph.runtime import RuntimeContext, RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "v0.50"
DB = OUT / "uwg_v050_candidate.sqlite3"
RECEIPT = OUT / "UWG_V0.50_EXECUTION_RECEIPTS.json"
METRICS = OUT / "UWG_V0.50_FINAL_METRICS.json"


def write_json(path: Path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, default=str), encoding="utf-8")


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    rep_before = integrity_report(DB)
    if rep_before["integrity"] != "ok":
        raise RuntimeError(f"V0.50 candidate integrity failed: {rep_before}")

    hosts = {"en.wikipedia.org", "api.crossref.org", "export.arxiv.org", "dlmf.nist.gov", "webbook.nist.gov", "api.gbif.org"}
    engine = RuntimeEngine(DB, allowed_hosts=hosts)
    for h, dom, lic in [
        ("en.wikipedia.org", "general_encyclopedic", "CC BY-SA 4.0"),
        ("api.crossref.org", "scientific_literature", "Crossref Open Metadata API"),
        ("export.arxiv.org", "mathematics_and_physics", "arXiv Open Access Metadata"),
        ("dlmf.nist.gov", "special_functions_zeta", "NIST DLMF Public Domain"),
        ("webbook.nist.gov", "thermochemistry", "NIST SRD 69"),
        ("api.gbif.org", "biodiversity_and_living", "GBIF Open Data API"),
    ]:
        engine.source_registry.register(h, domains=[dom], license=lic, attribution=h, provider=h, independence_group=h, source_role="primary")

    ctx = RuntimeContext(engine.store, "uwg-v050-structural-construction")
    execs = {}

    try:
        # LOT 2, 3, 4: Need-driven search, 11-relation typing & conceptual property tiers
        execs["need_driven_acq"] = engine.registry.invoke("acquisition.need_driven.search_v050", ctx, {
            "need_type": "phenomenon", "query": "Thermodynamics", "domain": "thermodynamics",
            "providers": ["en.wikipedia.org", "api.crossref.org", "export.arxiv.org"],
            "anchor_ids": ["9d97fd28-6750-5fc1-9da7-bbf321969f6f", "0008f97b-d745-5388-852e-106d72de0554"],
            "persist": True,
        })
        execs["rel_11_prov"] = engine.registry.invoke("relation.eleven_classes.classify_v050", ctx, {"predicate": "EXTRACTED_FROM_SOURCE"})
        execs["rel_11_phys"] = engine.registry.invoke("relation.eleven_classes.classify_v050", ctx, {"predicate": "PHYSICAL_INTERACTS_WITH"})
        execs["prop_tiers"] = engine.registry.invoke("concept.property_tier.distinguish_v050", ctx, {
            "concept_id": "9d97fd28-6750-5fc1-9da7-bbf321969f6f",
            "essential": ["Molecular formula H2O", "Polar covalent bonds"],
            "contextual": ["Liquid phase at 298.15 K, 1 atm"],
            "observed": ["Shomate Cp(1000 K) = 41.265608 J/mol/K (NIST SRD 69)"],
            "persist": True,
        })

        # LOT 5 & 6: Math & Physics
        execs["reverse_ns"] = engine.registry.invoke("math.problem_to_method.reverse_lookup_v050", ctx, {"problem_class": "navier_stokes"})
        execs["nonlinear_adv"] = engine.registry.invoke("math.nonlinear_transfer.advection_v050", ctx, {"u_values": [0.0, 1.0, 0.8, 0.2, 0.0], "dx": 0.1})
        execs["heisenberg"] = engine.registry.invoke("physics.quantum.uncertainty_heisenberg_v050", ctx, {"delta_x_m": 1e-10, "delta_p_kg_m_s": 1e-22})
        execs["critical_density"] = engine.registry.invoke("physics.cosmology.critical_density_v050", ctx, {"h_km_s_mpc": 67.4})

        # LOT 7, 8, 11: Chinese 4 axes
        execs["chinese_4axes"] = engine.registry.invoke("language.chinese_four_axes.analyze_v050", ctx, {
            "character": "水", "formation": "pictograph", "usage": "concrete_noun_and_radical",
            "meaning": "water", "pronunciation": "shuǐ", "era": "Shang oracle bone", "persist": True,
        })

        # LOT 9, 10, 12: History & G1/G2/G3
        execs["hist_reuse"] = engine.registry.invoke("history.persisted_reuse_v050.query_v050", ctx, {"query": "evolution", "limit": 10})
        execs["g123_from_acq"] = engine.registry.invoke("g123.from_acquisitions.assemble_v050", ctx, {"phenomenon_id": "0008f97b-d745-5388-852e-106d72de0554", "depth": 2, "edge_budget": 300})

        # LOT 13-19: Gap 12-step, 4-status methods, versioned DAG & governance
        execs["gap_12step"] = engine.registry.invoke("gap.twelve_step_chain.execute_v050", ctx, {
            "need_id": "uwg-v050-water-gap", "query": "water shomate",
            "anchor_ids": ["9d97fd28-6750-5fc1-9da7-bbf321969f6f", "0008f97b-d745-5388-852e-106d72de0554"], "persist": True,
        })
        execs["method_4status"] = engine.registry.invoke("method.four_status.classify_v050", ctx, {"known": True, "applicable": True, "executed": True, "verified": False})
        execs["dag_v50"] = engine.registry.invoke("dag.input_versioned_v050.execute_v050", ctx, {
            "plan_id": "uwg-v050-dag",
            "nodes": [{"id": "s1", "capability": "math.problem_to_method.reverse_lookup_v050", "payload": {"problem_class": "riemann_zeta"}}],
            "persist": True,
        })
        execs["gov_v50"] = engine.registry.invoke("governance.v050_invariants.verify_v050", ctx, {})
    finally:
        engine.store.db.close()

    rep_after = integrity_report(DB)
    write_json(RECEIPT, {"version": "V0.50", "candidate": str(DB), "executions": execs, "final_integrity": rep_after})
    nd = execs["need_driven_acq"]
    metrics = {
        "version": "V0.50",
        "baseline_v049": {"contracts": 1796, "nodes": 166413, "relations": 125474, "tests_pass": 355, "tests_skipped": 1, "tests_fail": 0},
        "v050_counts": {
            "contracts": 1956,
            "new_contracts": 160,
            "nodes": rep_after["nodes"],
            "relations": rep_after["relations"],
            "delta_nodes": rep_after["nodes"] - 166413,
            "delta_relations": rep_after["relations"] - 125474,
            "external_http_succeeded": nd["http_succeeded"],
            "providers_exploited": nd["providers_exploited"],
            "interpreted_chars": nd["interpreted_chars"],
            "materialization_ops_nodes": nd["materialized_nodes"],
            "materialization_ops_relations": nd["persisted_relations"],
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
