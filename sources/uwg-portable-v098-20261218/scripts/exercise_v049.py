from __future__ import annotations

import json
from pathlib import Path

from worldgraph.candidate_persistence_v040 import integrity_report
from worldgraph.runtime import RuntimeContext, RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "v0.49"
DB = OUT / "uwg_v049_candidate.sqlite3"
RECEIPT = OUT / "UWG_V0.49_EXECUTION_RECEIPTS.json"
METRICS = OUT / "UWG_V0.49_FINAL_METRICS.json"


def write_json(path: Path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, default=str), encoding="utf-8")


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    rep_before = integrity_report(DB)
    if rep_before["integrity"] != "ok":
        raise RuntimeError(f"V0.49 candidate integrity failed: {rep_before}")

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

    ctx = RuntimeContext(engine.store, "uwg-v049-universal-expansion")
    execs = {}

    try:
        # LOT 2 & 3: Query-driven multi-source discovery, fetch, resource classification & connected graph materialization
        execs["query_driven_ns"] = engine.registry.invoke("acquisition.query_driven.discover_and_fetch_v049", ctx, {
            "query": "Navier-Stokes equations", "domain": "fluid_mechanics",
            "providers": ["en.wikipedia.org", "api.crossref.org", "export.arxiv.org"],
            "anchor_ids": ["9d97fd28-6750-5fc1-9da7-bbf321969f6f", "0008f97b-d745-5388-852e-106d72de0554"],
            "persist": True,
        })
        execs["query_driven_zeta"] = engine.registry.invoke("acquisition.query_driven.discover_and_fetch_v049", ctx, {
            "query": "Riemann zeta function", "domain": "mathematics",
            "providers": ["dlmf.nist.gov", "api.crossref.org", "export.arxiv.org"],
            "anchor_ids": ["9d97fd28-6750-5fc1-9da7-bbf321969f6f"],
            "persist": True,
        })

        # LOT 4 & 5: Math (Hardy Z scan, poles/residues, Sobolev H^1) & Physics (Arrhenius, Hess)
        execs["hardy_z_scan"] = engine.registry.invoke("math.hardy_z.critical_line_scan_v049", ctx, {"t_start": 13.8, "t_end": 14.5, "steps": 12, "dps": 20})
        execs["singularity_residues"] = engine.registry.invoke("math.singularity.poles_residues_v049", ctx, {"expression": "1/((z - 1)*(z - 2))", "var": "z"})
        execs["sobolev_h1"] = engine.registry.invoke("math.sobolev_norm.discrete_eval_v049", ctx, {"u_values": [0.0, 0.5, 1.0, 0.5, 0.0], "dx": 0.25})
        execs["arrhenius"] = engine.registry.invoke("physics.chemistry.arrhenius_rate_v049", ctx, {"A": 1e10, "ea_j_mol": 50000.0, "temperature_k": 350.0})
        execs["hess_cycle"] = engine.registry.invoke("physics.thermochemistry.hess_cycle_v049", ctx, {"step_enthalpies_kj_mol": [-110.5, -283.0]})

        # LOT 6, 7, 10: Chinese character formation vs usage
        execs["chinese_formation_usage"] = engine.registry.invoke("language.chinese_formation_usage.analyze_v049", ctx, {
            "character": "來", "formation_category": "pictograph", "usage_category": "phonetic_loan",
            "radical": "人", "phonetic": "lai", "persist": True,
        })

        # LOT 8, 9, 11: Method-to-modern trace & G1/G2/G3
        execs["method_to_modern"] = engine.registry.invoke("knowledge_history.method_to_modern.trace_v049", ctx, {
            "historical_method": "Euler-Maclaurin summation", "modern_application": "High-precision Zeta analytic continuation",
            "documented_steps": ["1735 Euler-Maclaurin", "1859 Riemann memoir", "2026 mpmath"], "persist": True,
        })
        execs["g123_assemble"] = engine.registry.invoke("g123.substantive_assemble.run_v049", ctx, {"phenomenon_id": "0008f97b-d745-5388-852e-106d72de0554", "depth": 2, "edge_budget": 300})

        # LOT 12-17: Input-versioned DAG & Governance
        execs["dag_resume"] = engine.registry.invoke("dag.input_versioned.resume_v049", ctx, {
            "plan_id": "uwg-v049-dag-plan",
            "nodes": [{"id": "s1", "capability": "math.hardy_z.critical_line_scan_v049", "payload": {"t_start": 13.8, "t_end": 14.5, "steps": 8, "dps": 20}}],
            "persist": True,
        })
        execs["gov_invariants"] = engine.registry.invoke("governance.v049_invariants.check_v049", ctx, {})
    finally:
        engine.store.db.close()

    rep_after = integrity_report(DB)
    write_json(RECEIPT, {"version": "V0.49", "candidate": str(DB), "executions": execs, "final_integrity": rep_after})
    ns_res, z_res = execs["query_driven_ns"], execs["query_driven_zeta"]
    metrics = {
        "version": "V0.49",
        "baseline_v048": {"contracts": 1646, "nodes": 166365, "relations": 125395, "tests_pass": 352, "tests_skipped": 1, "tests_fail": 0},
        "v049_counts": {
            "contracts": 1796,
            "new_contracts": 150,
            "nodes": rep_after["nodes"],
            "relations": rep_after["relations"],
            "delta_nodes": rep_after["nodes"] - 166365,
            "delta_relations": rep_after["relations"] - 125395,
            "external_http_succeeded": ns_res["http_succeeded"] + z_res["http_succeeded"],
            "providers_exploited": sorted(set(ns_res["providers_exploited"]) | set(z_res["providers_exploited"])),
            "interpreted_chars": ns_res["interpreted_chars"] + z_res["interpreted_chars"],
            "materialized_nodes": ns_res["materialized_nodes"] + z_res["materialized_nodes"],
            "persisted_sourced_relations": ns_res["persisted_relations"] + z_res["persisted_relations"],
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
