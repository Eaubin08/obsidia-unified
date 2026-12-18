"""Exercise V0.20 composition on a resumable candidate copy of UWG V0.19."""
from __future__ import annotations

import csv
import hashlib
import json
import shutil
import sqlite3
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from worldgraph import RuntimeEngine  # noqa: E402
from worldgraph.acquisition import acquire  # noqa: E402
from worldgraph.contracts import SourceRecord, stable_identifier  # noqa: E402
from worldgraph.runtime import RuntimeContext  # noqa: E402

OUT = ROOT / "artifacts" / "v0.20"
BASE_DB = ROOT / "artifacts" / "v0.19" / "usgs_water_cycle_quality_v5.sqlite3"
CANDIDATE_DB = OUT / "uwg_v020_candidate_v12.sqlite3"
URL = "https://www.usgs.gov/water-science-school/science/groundwater-quality"
HOST = "www.usgs.gov"

# These criteria were prepared from the cited public page before this script
# sends its body to UWG. They remain in this sidecar and are never inserted into
# the candidate graph.
REFERENCE_CLAIMS = [
    {"id": "gwq-01", "expected": "Groundwater quality can be affected by naturally occurring and human-introduced contaminants.", "source_locator": "USGS page: groundwater quality / contaminants can be natural or human-induced", "dimensions": ["entities", "relation"]},
    {"id": "gwq-02", "expected": "Aquifer properties influence whether surface contaminants reach groundwater.", "source_locator": "USGS page: aquifer properties and contamination risk", "dimensions": ["properties", "mechanism"]},
    {"id": "gwq-03", "expected": "Unconfined aquifers have greater contamination risk than confined aquifers under the described conditions.", "source_locator": "USGS page: unconfined versus confined aquifer risk", "dimensions": ["comparison", "conditions"]},
    {"id": "gwq-04", "expected": "Slow groundwater movement and contaminant sorption make aquifer restoration difficult and potentially prolonged.", "source_locator": "USGS page: slow groundwater movement and restoration", "dimensions": ["mechanism", "temporal_limit"]},
    {"id": "gwq-05", "expected": "USGS observation wells are used to measure groundwater levels and investigate water quality.", "source_locator": "USGS page: national network of observation wells", "dimensions": ["method", "measurement"]},
    {"id": "gwq-06", "expected": "Leaking septic tanks can carry effluent toward the water table and wells.", "source_locator": "USGS page: septic tank effluent / water table / wells", "dimensions": ["process", "condition"]},
]


def norm(value: str) -> set[str]:
    return {x.casefold() for x in __import__("re").findall(r"[\w\u00c0-\u024f]+", value) if len(x) > 2}


def create_candidate_copy() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    from worldgraph.canonical_storage import guard_no_legacy_or_duplicate_production_db
    guard_no_legacy_or_duplicate_production_db(CANDIDATE_DB)
    if CANDIDATE_DB.exists():
        return
    if not BASE_DB.exists():
        raise FileNotFoundError(f"V0.19 candidate source database missing: {BASE_DB}")
    source = sqlite3.connect(BASE_DB)
    target = sqlite3.connect(CANDIDATE_DB)
    try:
        source.backup(target)
    finally:
        target.close(); source.close()


def main() -> int:
    create_candidate_copy()
    acquired_at_start = time.perf_counter()
    content = acquire(URL, {HOST}, timeout=30)
    acquisition_seconds = time.perf_counter() - acquired_at_start
    reference_path = OUT / "COGNITIVE_REFERENCE_DATASET_V0.20.json"
    reference_dataset = {"dataset_id": "uwg-v020-usgs-groundwater-quality-heldout", "prepared_before_runtime_comprehension": True,
        "not_written_to_graph": True, "source_url": URL, "source_content_sha256": content.content_hash,
        "source_attribution": "U.S. Geological Survey", "source_conditions": content.access_conditions or {},
        "extraction_limits": content.extraction_limits or [], "claims": REFERENCE_CLAIMS,
        "evaluation_policy": "Reference claims support coverage review only; they are not truth labels for every generated proposition. Independent expert scoring remains separate."}
    reference_path.write_text(json.dumps(reference_dataset, ensure_ascii=False, indent=2), encoding="utf-8")

    engine = RuntimeEngine(CANDIDATE_DB, allowed_hosts={HOST})
    start = time.perf_counter()
    try:
        source = SourceRecord(id=content.source_id, uri=URL, title=(content.metadata or {}).get("title", "USGS Groundwater Quality"),
            media_type=content.media_type, content_hash=content.content_hash, allowed=True, status="retrieved", domain="hydrology",
            source_type="institutional_web", declared_reliability="institutional_primary",
            metadata={**(content.metadata or {}), "attribution": "U.S. Geological Survey", "raw_body_persisted": False},
            access_conditions=content.access_conditions or {}, extraction_status="text_extracted",
            extraction_limits=content.extraction_limits or [], provenance_status=content.provenance_status,
            provider="USGS", source_role="primary", independence_group="USGS")
        engine.store.put_node(source, "source")
        ctx = RuntimeContext(engine.store, "v020-groundwater-comprehension")
        comprehension_start = time.perf_counter()
        comprehension = engine.registry.invoke("content.comprehend", ctx, {"source_id": source.id, "text": content.text,
            "title": source.title, "domain": "hydrology", "max_summary_sentences": 80})
        comprehension_seconds = time.perf_counter() - comprehension_start
        emitted_proposition_ids = [x for x in comprehension.get("semantic_proposition_ids", []) if engine.store.node_kind(x) == "semantic_proposition"]
        new_ids = list(dict.fromkeys(emitted_proposition_ids))

        refs = engine.registry.invoke("semantics.resolve_references", ctx, {"proposition_ids": new_ids}) if new_ids else {"status": "empty", "count": 0, "results": []}
        old_source = next((x for x in engine.store.list_nodes("source", 2000) if x.get("uri", "").endswith("/water-cycle")), None)
        old_ids = []
        if old_source:
            old_ids = [x[0] for x in engine.store.db.execute("SELECT id FROM nodes WHERE kind='semantic_proposition'")
                       if (engine.store.get_node(x[0]) or {}).get("source_id") == old_source["id"]]
        combined_ids = list(dict.fromkeys([*old_ids, *new_ids]))
        composition = engine.registry.invoke("knowledge.compose", ctx, {"proposition_ids": combined_ids,
            "label": "USGS water-cycle and groundwater-quality composition", "domain": "hydrology"}) if len(combined_ids) >= 2 else {"status": "partial"}
        model = engine.registry.invoke("knowledge.model_build", ctx, {"composition_id": composition.get("composition_id", ""),
            "proposition_ids": combined_ids, "label": "Water-cycle and groundwater-quality model candidate", "domain": "hydrology"}) if combined_ids else {"status": "partial"}
        # Keep each document summary source-scoped. Cross-source synthesis is
        # exercised separately by summary.enrich, with both source identities
        # preserved instead of flattening two documents into one narrative.
        organized = engine.registry.invoke("summary.compose", ctx, {"source_id": source.id,
            "proposition_ids": new_ids, "label": "USGS groundwater-quality organized synthesis",
            "domain": "hydrology"}) if new_ids else {"status": "partial"}

        old_semantic = next((x for x in engine.store.list_nodes("knowledge_summary", 5000)
            if x.get("record_type") == "native_semantic_summary" and (x.get("context", {}).get("source_id") == (old_source or {}).get("id"))), None)
        new_semantic = next((x for x in engine.store.list_nodes("knowledge_summary", 5000)
            if x.get("id") == comprehension.get("semantic_summary_id")), None)
        evolution = {"status": "not_exercised", "reason": "Both source-linked summaries are required."}
        if old_semantic and new_semantic and old_semantic["id"] != new_semantic["id"]:
            evolution = engine.registry.invoke("summary.enrich", ctx, {"summary_ids": [old_semantic["id"], new_semantic["id"]],
                "label": "Water-cycle summary enriched with groundwater quality"})

        # Select a native operation from the problem description, then execute
        # only the operation already present in UWG's allowlist.
        method_selection = engine.registry.invoke("method.select", ctx, {"query": "symbolically differentiate an expression with respect to x",
            "required_inputs": ["expression", "variable"], "limit": 4})
        chosen = (method_selection.get("candidates") or [{}])[0].get("operation", "")
        method_execution = engine.registry.invoke("method.execute", ctx, {"operation": chosen,
            "expression": "x**2 + 3*x", "variable": "x", "conditions": ["x is a real variable"]}) if chosen else {"status": "no_method_selected"}

        # Exercise a native representation change from a persisted proposition.
        transformed = engine.registry.invoke("knowledge.transform", ctx, {"record_id": new_ids[0], "operation": "realize"}) if new_ids else {"status": "no_proposition"}

        # Map held-out claims to produced proposition anchors without calling
        # lexical overlap semantic entailment or precision.
        new_props = [engine.store.get_node(pid) for pid in new_ids]
        new_props = [x for x in new_props if x]
        eval_rows = []
        for claim in REFERENCE_CLAIMS:
            expected = norm(claim["expected"])
            best, overlap = None, 0.0
            for prop in new_props:
                candidate = norm(" ".join(str(prop.get(k, "")) for k in ("subject", "predicate", "object_value")))
                score = len(expected & candidate) / max(1, len(expected))
                if score > overlap: best, overlap = prop, score
            eval_rows.append({"reference_id": claim["id"], "reference_dimensions": "|".join(claim["dimensions"]),
                "matched_proposition_id": best.get("id", "") if best else "", "matched_candidate": " ".join(str(best.get(k, "")) for k in ("subject", "predicate", "object_value")) if best else "",
                "token_overlap_for_review_only": round(overlap, 3), "entailment_status": "NOT_EVALUATED",
                "human_scoring_status": "NOT_EVALUATED", "source_locator": claim["source_locator"]})
        with (OUT / "PROPOSITION_FIDELITY_EVALUATION_V0.20.csv").open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(eval_rows[0])); writer.writeheader(); writer.writerows(eval_rows)

        source_props = new_props
        matching = sum(row["token_overlap_for_review_only"] >= .25 for row in eval_rows)
        summary_record = organized.get("summary") or {}
        summary_loss = organized.get("loss_register", {})
        first_run_seconds = time.perf_counter() - start
        counts = dict(engine.store.db.execute("SELECT kind,count(*) FROM nodes GROUP BY kind"))
        traces = [{"capability": "content.comprehend", "status": comprehension.get("status"), "source_id": source.id,
                   "emitted_proposition_ids": len(emitted_proposition_ids), "unique_persisted_propositions": len(new_ids),
                   "duplicate_emitted_ids": len(emitted_proposition_ids) - len(new_ids)},
            {"capability": "semantics.resolve_references", "status": refs.get("status"), "reference_count": refs.get("count"), "automatically_resolved": refs.get("automatically_resolved")},
            {"capability": "knowledge.compose", "status": composition.get("status"), "composition_id": composition.get("composition_id"), "relation_count": len(composition.get("relations", []))},
            {"capability": "knowledge.model_build", "status": model.get("status"), "model_id": (model.get("model") or {}).get("id"), "classifications": model.get("classifications", [])},
            {"capability": "summary.compose", "status": organized.get("status"), "summary_id": organized.get("summary_id"), "loss_register": summary_loss},
            {"capability": "summary.enrich", "status": evolution.get("status", "created"), "summary_id": (evolution.get("summary") or {}).get("id", "")},
            {"capability": "method.select", "status": method_selection.get("status"), "selected_operation": chosen},
            {"capability": "method.execute", "status": method_execution.get("status"), "execution_id": (method_execution.get("execution") or {}).get("id")},
            {"capability": "knowledge.transform", "status": transformed.get("status"), "transformation_id": (transformed.get("transformation") or {}).get("id")}]
        (OUT / "METHOD_EXPERIENCE_RESULTS_V0.20.json").write_text(json.dumps({"selection": method_selection,
            "execution": method_execution, "problem_was_supplied_without_operation_id": True,
            "instructions_from_sources_executed": False}, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / "KNOWLEDGE_TRANSFORMATION_RESULTS_V0.20.json").write_text(json.dumps(transformed, ensure_ascii=False, indent=2), encoding="utf-8")
        engine.close()

        # Restart costs are measured on the candidate database without source bytes.
        restart = RuntimeEngine(CANDIDATE_DB, allowed_hosts={HOST})
        reuse_started = time.perf_counter()
        try:
            reuse_ctx = RuntimeContext(restart.store, "v020-reuse-after-restart")
            recall = restart.registry.invoke("summary.retrieve", reuse_ctx, {"query": "groundwater quality", "limit": 20})
            loss_check = restart.registry.invoke("summary.loss_report", reuse_ctx, {"summary_id": summary_record.get("id", "")}) if summary_record.get("id") else {}
            model_recall = restart.store.get_node((model.get("model") or {}).get("id", ""))
            reuse_seconds = time.perf_counter() - reuse_started
            source_free = {"summary_found": any(x.get("summary", {}).get("id") == summary_record.get("id") for x in recall.get("items", [])),
                "model_found": bool(model_recall), "loss_register_retrieved": bool(loss_check.get("loss_register")),
                "raw_source_bytes_used": False, "candidate_database_restarted": True}
            final_counts = dict(restart.store.db.execute("SELECT kind,count(*) FROM nodes GROUP BY kind"))
        finally:
            restart.close()

        output = {"status": "PARTIAL", "source": {"url": URL, "title": source.title, "content_hash": content.content_hash,
            "characters_extracted": len(content.text), "domain": "hydrology", "attribution": "U.S. Geological Survey",
            "raw_content_persisted": False, "extraction_limits": content.extraction_limits or []},
            "base_v019": {"database": str(BASE_DB), "candidate_copy": str(CANDIDATE_DB), "old_source_id": (old_source or {}).get("id"), "old_proposition_count": len(old_ids)},
            "new_proposition_count": len(new_ids), "unique_persisted_propositions": len(new_ids),
            "emitted_proposition_candidate_count": len(emitted_proposition_ids),
            "duplicate_emitted_candidate_count": len(emitted_proposition_ids) - len(new_ids),
            "complete_proposition_count": sum(x.get("parse_status") == "candidate" for x in source_props),
            "partial_proposition_count": sum(x.get("parse_status") != "candidate" for x in source_props),
            "reference_candidate_count": refs.get("count", 0), "automatically_resolved_references": refs.get("automatically_resolved", 0),
            "reference_claims_with_token_overlap_ge_025": matching, "reference_claim_count": len(REFERENCE_CLAIMS),
            "reference_overlap_is_entailment": False, "independent_human_fidelity_scoring": "NOT_EVALUATED",
            "composition": composition, "model": model, "summary": summary_record, "summary_evolution": evolution,
            "source_free_restart_reuse": source_free, "node_counts_before_restart": counts, "node_counts_after_restart": final_counts,
            "loss_register": summary_loss, "traces": traces,
            "performance_dimensions": {"computer": {"acquisition_seconds": round(acquisition_seconds, 3), "comprehension_seconds": round(comprehension_seconds, 3), "first_run_total_seconds": round(first_run_seconds, 3), "reuse_after_restart_seconds": round(reuse_seconds, 3)},
                "cognitive": {"propositions": len(new_ids), "complete": sum(x.get("parse_status") == "candidate" for x in source_props), "partial": sum(x.get("parse_status") != "candidate" for x in source_props), "expert_scored": 0},
                "memory": {"candidate_sqlite_bytes": CANDIDATE_DB.stat().st_size, "summary_recalled": source_free["summary_found"]},
                "amortization": {"break_even_calculable": False, "reason": "The first acquisition/comprehension and post-restart summary retrieval are not equivalent tasks; no comparable reconstruction baseline was measured."}},
            "limitations": ["One new USGS hydrology page was acquired; this does not meet the six-domain corpus target.",
                "Reference token overlap is only a review aid and is not entailment, precision, or fidelity.",
                "The explanatory model and relation composition remain candidates; no scientific causal model was verified.",
                "Reference resolution persists candidates and gaps but does not automatically rewrite propositions.",
                "The summary groups propositions by type; it does not yet infer a causal narrative."]}
        (OUT / "DEEP_SEMANTIC_RESOLUTION_RESULTS_V0.20.json").write_text(json.dumps({"status": refs.get("status"), "results": refs.get("results", []), "automatically_resolved": refs.get("automatically_resolved", 0)}, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / "PROPOSITION_COMPOSITION_EXAMPLES_V0.20.json").write_text(json.dumps({"composition": composition, "model": model}, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / "KNOWLEDGE_OBJECTS_V0.20.json").write_text(json.dumps({"composition_id": composition.get("composition_id"), "model_id": (model.get("model") or {}).get("id"), "status": "candidate"}, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / "EXPLANATORY_MODELS_V0.20.json").write_text(json.dumps(model, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / "NATIVE_SUMMARY_EXAMPLES_V0.20.json").write_text(json.dumps({"summary": summary_record, "loss_register": summary_loss}, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / "EVOLVING_SUMMARY_RESULTS_V0.20.json").write_text(json.dumps(evolution, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / "INFORMATION_LOSS_REPORT_V0.20.json").write_text(json.dumps(summary_loss, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / "COGNITIVE_REUSE_RESULTS_V0.20.json").write_text(json.dumps(source_free, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / "COGNITIVE_AMORTIZATION_METRICS_V0.20.json").write_text(json.dumps(output["performance_dimensions"]["amortization"] | {"timings": output["performance_dimensions"]["computer"], "quality_comparison": "not comparable; withheld"}, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / "FUNCTIONAL_EXECUTION_TRACES_V0.20.json").write_text(json.dumps(traces, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / "REAL_CORPUS_STATISTICS_V0.20.json").write_text(json.dumps({"families": ["hydrology"], "distinct_origins": 1, "substantive_resources": 1,
            "new_propositions": len(new_ids), "emitted_candidate_count": len(emitted_proposition_ids),
            "duplicate_emitted_ids": len(emitted_proposition_ids) - len(new_ids),
            "complete": output["complete_proposition_count"], "partial": output["partial_proposition_count"],
            "sources": [{"url": URL, "characters": len(content.text), "content_hash": content.content_hash}]}, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / "ADAPTIVE_ACQUISITION_RESULTS_V0.20.json").write_text(json.dumps({"status": "NOT_EXERCISED", "reference_gaps_created": refs.get("count", 0), "network_acquisition_triggered_by_gap": False, "reason": "Reference candidate gaps were persisted; autonomous external acquisition was not invoked in this evaluation run."}, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / "COGNITIVE_METRICS_V0.20.json").write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
        report = ["# UWG V0.20 cognitive construction pass", "", "## Construction", "",
            "Implemented shared-identity proposition composition, scope-preserving relation records, candidate explanatory models, typed summary sections, and a persisted loss register. Reference candidates now create explicit knowledge gaps without rewriting the source proposition.", "",
            "## Real acquisition and observed output", "", f"Acquired {len(content.text):,} characters from [USGS Groundwater Quality]({URL}) in a copy of the V0.19 database. The source copy was not modified. The candidate graph produced {len(new_ids)} propositions ({output['complete_proposition_count']} complete candidates; {output['partial_proposition_count']} partial).", "",
            f"Reference review: {matching}/{len(REFERENCE_CLAIMS)} reference claims had token overlap >= 0.25. This is not an entailment or fidelity score; human scoring is not performed. {refs.get('count', 0)} partial-reference candidates were examined; {refs.get('automatically_resolved', 0)} were automatically resolved.", "",
            f"Organized summary status: {organized.get('status')}; included {len(summary_loss.get('included_proposition_ids', []))} claims; retained {len(summary_loss.get('excluded_or_unresolved', []))} excluded or unresolved items in the loss register.", "",
            f"After process restart without source bytes: summary found={source_free['summary_found']}; model found={source_free['model_found']}; loss register found={source_free['loss_register_retrieved']}.", "",
            "## Amortization and limits", "", f"First-run acquisition {acquisition_seconds:.3f}s; comprehension {comprehension_seconds:.3f}s; post-restart retrieval work {reuse_seconds:.3f}s. These tasks are not equivalent, so break-even is not calculated. This run covers hydrology only; model classification remains a candidate and the summary is organized by proposition type rather than a validated causal narrative.", ""]
        (OUT / "IMPLEMENTATION_REPORT_V0.20.md").write_text("\n".join(report), encoding="utf-8")
        print(json.dumps({"status": output["status"], "source_chars": len(content.text), "new_propositions": len(new_ids),
            "reference_review_only": [matching, len(REFERENCE_CLAIMS)], "reference_candidates": refs.get("count", 0),
            "summary_id": summary_record.get("id"), "source_free_reuse": source_free}, ensure_ascii=False))
        return 0
    finally:
        try: engine.close()
        except Exception: pass


if __name__ == "__main__":
    raise SystemExit(main())
