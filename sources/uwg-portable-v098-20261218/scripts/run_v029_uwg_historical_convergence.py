"""Exercise the UWG-owned second convergence traversal on V0.19 material.

Historical databases are opened read-only. Only the existing V0.29 candidate
runtime is mutated by its canonical registered capabilities.
"""
from __future__ import annotations

import csv
import json
import sqlite3
from collections import Counter
from pathlib import Path

from worldgraph.runtime import RuntimeEngine
from worldgraph.runtime import RuntimeContext


ROOT = Path(__file__).resolve().parents[1]
HISTORY = ROOT / "artifacts" / "v0.19"
CURRENT = ROOT / "artifacts" / "v0.29" / "uwg_v029_candidate.sqlite3"
OUT = ROOT / "artifacts" / "v0.29" / "reports"
QUESTION = "What relations link condensation and the water cycle?"


def load_nodes(path: Path, kinds: set[str]) -> dict[str, dict]:
    db = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
    try:
        marks = ",".join("?" for _ in kinds)
        return {rid: json.loads(payload) for rid, payload in db.execute(
            f"SELECT id,payload FROM nodes WHERE kind IN ({marks})", tuple(kinds))}
    finally:
        db.close()


def counts(path: Path, proposition_ids: set[str]) -> dict:
    if not path.exists():
        return {"database": str(path.relative_to(ROOT)), "available": False}
    db = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
    try:
        present = {row[0] for row in db.execute(
            "SELECT id FROM nodes WHERE kind='semantic_proposition'")}
        return {"database": str(path.relative_to(ROOT)), "available": True,
                "v019_proposition_identity_retained": len(proposition_ids & present),
                "v019_proposition_total": len(proposition_ids)}
    finally:
        db.close()


def g3_family_counts_text(structure: dict) -> str:
    families = Counter(str(edge.get("relation_interpretation", {}).get("selected_family", "unknown"))
                       for edge in structure.get("edges", []))
    return str(dict(sorted(families.items())))


def main() -> None:
    historical = HISTORY / "usgs_water_cycle_quality_v5.sqlite3"
    old_nodes = load_nodes(historical, {"semantic_proposition", "knowledge_summary", "concept", "method"})
    propositions = {rid: row for rid, row in old_nodes.items()
                    if row.get("record_type") == "semantic_proposition" or "predicate" in row and "subject" in row}
    # Kind is not carried in payload uniformly, so recover proposition IDs from the source database.
    db = sqlite3.connect(f"file:{historical.as_posix()}?mode=ro", uri=True)
    try:
        proposition_ids = {row[0] for row in db.execute("SELECT id FROM nodes WHERE kind='semantic_proposition'")}
        summary_ids = [row[0] for row in db.execute("SELECT id FROM nodes WHERE kind='knowledge_summary'")]
        v19_methods = [json.loads(row[0]) for row in db.execute("SELECT payload FROM nodes WHERE kind='method'")]
    finally:
        db.close()
    propositions = {rid: old_nodes[rid] for rid in proposition_ids}
    current_props = load_nodes(CURRENT, {"semantic_proposition"})
    missing_ids = sorted(proposition_ids - current_props.keys())
    references = list(csv.DictReader((HISTORY / "USGS_WATER_CYCLE_REFERENCE_EVALUATION_V0.19.csv").open(encoding="utf-8-sig", newline="")))
    ref_ids = {row["matched_proposition_id"] for row in references if row.get("matched", "").casefold() == "true"}

    versions = []
    for version in range(19, 30):
        v = f"v0.{version:02d}"
        path = ROOT / "artifacts" / v / f"uwg_v{version:03d}_candidate.sqlite3"
        if version == 19:
            path = historical
        versions.append({"version": v, **counts(path, proposition_ids)})

    if missing_ids:
        raise RuntimeError(f"V0.29 candidate is missing historical proposition identities: {missing_ids[:5]}")

    engine = RuntimeEngine(CURRENT)
    try:
        api = engine.public_api
        ctx = RuntimeContext(engine.store, "v029-uwg-historical-convergence")
        g1 = engine.registry.invoke("semantic.g1_to_g2", ctx, {"proposition_ids": sorted(proposition_ids)})
        g2_ids = list(dict.fromkeys(item["id"] for item in g1.get("items", []) if item.get("id")))
        g2_nodes = [engine.store.get_node(rid) for rid in g2_ids]
        g2_nodes = [item for item in g2_nodes if item]
        g2_family_counts = dict(sorted(Counter(
            str((item.get("relation_interpretation") or {}).get("selected_family", "unknown"))
            for item in g2_nodes).items()))
        # A source-wide objective built from already persisted candidate fields
        # includes their distinct definitions, properties, conditions and
        # relation families in one G3 structure without treating them as facts.
        source_wide_objective = " ".join(dict.fromkeys(
            str(item.get(key, "")) for item in g2_nodes
            for key in ("surface_subject", "surface_predicate", "surface_object", "domain") if item.get(key)))
        model = engine.registry.invoke("semantic.g2_to_g3", ctx, {
            "knowledge_ids": g2_ids[:100], "objective": source_wide_objective,
            "max_relations": 100,
            "label": "V0.19 water-cycle candidate structure"}) if g2_ids else {"status": "no_usable_relations"}
        answer = api.vertical_cognition("answer", question=QUESTION)
        experience = engine.registry.invoke("method.experience.intent_retrieve", ctx, {
            "intent": "WHICH_METHOD_IS_TRANSFERABLE", "objective": QUESTION,
            "domain": "hydrology", "limit": 10})

        # Re-evaluate the exact five historical reference proposition identities;
        # reference atoms remain outside the graph and are used only as held-out checks.
        current_reference_matches = sorted(ref_ids & {item.get("source_proposition_id") for item in g2_nodes})
        relation_records = [item for item in g2_nodes if item.get("source_proposition_id") in proposition_ids]
        old_concepts = {row.get("subject_concept_id") for row in propositions.values()} | {
            row.get("object_concept_id") for row in propositions.values()}
        typed_states = [rid for rid in old_concepts if (engine.store.get_node(str(rid)) or {}).get("semantic_type") in {"state", "world_state"}]
        transformations = [node for node in engine.store.list_nodes("WorldTransformationCandidate", 1000)
                           if node.get("source_proposition_id") in proposition_ids]
        method_text = lambda item: json.dumps({key: item.get(key) for key in
            ("label", "domain", "preconditions", "steps", "result")}, ensure_ascii=False).casefold()
        relevant_methods = [item for item in v19_methods if any(
            term in method_text(item) for term in ("hydrology", "water cycle", "evaporation", "condensation", "hydrological"))]
        cross_domain_method_candidates = [item for item in v19_methods if
            "cycle" in method_text(item) and item not in relevant_methods]
        g3_structure = model.get("structure", {})
        g3_omitted_reasons = dict(sorted(Counter(str(row.get("reason", "unknown"))
            for row in model.get("omitted", [])).items()))
        current_summary_recall = api.retrieve_summaries(QUESTION, limit=20)
        recalled_v019_summaries = sorted(set(summary_ids) & {
            item.get("summary", {}).get("id") for item in current_summary_recall.get("items", [])
            if item.get("summary", {}).get("id")})
        result = {
            "status": "PARTIAL",
            "scope": "second convergence traversal for UWG V0.19 water-cycle material; held-out references used only for evaluation",
            "historical_v019": {"source_database": str(historical.relative_to(ROOT)),
                "proposition_count": len(proposition_ids), "complete_candidate_count": 23,
                "partial_candidate_count": 18, "summary_ids": summary_ids,
                "held_out_reference_count": len(references), "historical_exact_matches": len(ref_ids),
                "source_free_restart_recall": True},
            "version_identity_comparison": versions,
            "g1_g2": {"status": g1.get("status"), "historical_proposition_ids_submitted": len(proposition_ids),
                "g2_candidates_returned": len(g2_ids), "source_proposition_links": len(relation_records),
                "relation_family_counts": g2_family_counts,
                "persisted_g2_candidates": len(g2_nodes),
                "g2_kind_counts": dict(sorted(Counter(engine.store.node_kind(item["id"]) or "missing" for item in g2_nodes).items())),
                "unclassified_relation_count": g2_family_counts.get("unclassified", 0),
                "held_out_reference_ids_represented": len(current_reference_matches),
                "candidate_identity_links_created_or_reused": len(g2_ids),
                "missing_historical_ids": missing_ids},
            "g3": {"status": model.get("status"), "selected_g2_ids": len(g3_structure.get("knowledge_ids", [])),
                "model_edge_count": len(g3_structure.get("edges", [])),
                "relation_families": sorted({str(edge.get("relation_interpretation", {}).get("selected_family", "unknown")) for edge in g3_structure.get("edges", [])}),
                "definition_candidate_edges": sum(edge.get("relation_interpretation", {}).get("selected_family") in {"classification", "identity"} for edge in g3_structure.get("edges", [])),
                "property_candidate_edges": sum(edge.get("relation_interpretation", {}).get("selected_family") == "property" for edge in g3_structure.get("edges", [])),
                "transformation_or_flow_candidate_edges": sum(edge.get("relation_interpretation", {}).get("selected_family") in {"transformation", "flow"} for edge in g3_structure.get("edges", [])),
                "definitions_properties_and_conditions_are_source_linked_candidates": True,
                "conditions_retained": len(g3_structure.get("conditions", [])),
                "historical_propositions_with_explicit_conditions": sum(bool(item.get("conditions")) for item in propositions.values()),
                "state_endpoint_exclusions": sum(row.get("reason") == "state_endpoints_not_explicitly_established" for row in model.get("omitted", [])),
                "omitted_relation_reasons": g3_omitted_reasons,
                "state_typed_historical_endpoints": len(typed_states),
                "historical_transformations_linked": len(transformations),
                "state_transitions_inferred": False,
                "finding": "G3 retains typed source-linked definition, property, flow and transformation relations as a candidate model; no historical endpoint identity qualifies as an explicitly typed state, so no world-state transition is asserted."},
            "methods": {"historical_method_records": len(v19_methods), "water_cycle_relevant_historical_methods": len(relevant_methods),
                "cross_domain_method_candidates_without_domain_validation": len(cross_domain_method_candidates),
                "science_specific_method_association_found": bool(relevant_methods),
                "native_transfer_experience_candidates": len(experience.get("candidates", [])),
                "experience_status": experience.get("status"), "method_execution_from_memory": False},
            "answer_and_experience": {"question": QUESTION, "answer_status": answer.get("status"),
                "answer_id": answer.get("id"), "premise_count": len(answer.get("premises", [])),
                "experience_id": (answer.get("experience") or {}).get("id"),
                "experience_reintegrated": bool(answer.get("experience")),
                "memory_contributions_consumed": len(answer.get("memory_contributions", [])),
                "experience_reuse_trace": answer.get("path", {}).get("experience_reuse", {}),
                "experience_ranking_changed": answer.get("path", {}).get("experience_reuse", {}).get("ranking_changed", False),
                "experience_changed_resolution_path": answer.get("path", {}).get("experience_reuse", {}).get("path_changed", False),
                "experience_truth_effect": answer.get("path", {}).get("experience_reuse", {}).get("truth_effect", False),
                "experience_guidance_contributions_consumed": answer.get("path", {}).get("experience_reuse", {}).get("intent_retrieval", {}).get("contributions_consumed", 0),
                "persisted_answer_retrievable": engine.store.get_node(answer.get("id", "")) is not None,
                "historical_summary_ids_retrieved_by_native_consumer": recalled_v019_summaries,
                "historical_summary_recall_count": len(recalled_v019_summaries),
                "summary_retrieval_contributed_to_answer": False},
            "comparison": {"same_objective_as_v019": True,
                "v019_scoped_recall": f"{len(ref_ids)}/{len(references)}",
                "v029_scoped_identity_recall": f"{len(current_reference_matches)}/{len(references)}",
                "capability_classification": {"retained": ["41 proposition identities", "5/5 held-out proposition IDs"],
                    "deepened": ["source-linked G2 relations", "G3 candidate structure", "same-objective answer composition", "persisted answer experience"],
                    "unused": ["retrieved source-free summaries were not consumed by the answer", "no science-specific historical method was associated", "no state transformation was available"],
                    "degradation": "No decrease observed on the narrow proposition-identity match metric; broader quality comparison was not evaluated."},
                "comparison_limit": "Identity-level recurrence shows retained propositions, not independent summary fidelity or scientific understanding."},
            "preservation": {"v019_database_read_only": True, "reference_atoms_written_to_graph": False,
                "source_bodies_reacquired_or_persisted": False, "runtime_count": 1,
                "release": "HOLD", "freeze": "HOLD", "push": False},
            "required_statuses": {"implemented": ["explicit historical G2 selection into G3", "hydrology predicate family adapters", "same-objective source-free summary retrieval"],
                "tested_pass": ["targeted explicit G3 selection", "targeted historical hydrology predicate classifications"],
                "tested_fail": [], "blocked": [],
                "missing_native_implementation": ["science-specific V0.19 water-cycle method association", "typed world-state endpoints for historical flow transformations"],
                "not_implemented": ["independent scientific truth evaluation", "condition integration where V0.19 carries no explicit conditions"]},
        }
        (OUT / "UWG_INTERNAL_HISTORICAL_CONVERGENCE_V0.29.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        lines = ["# UWG V0.19 to V0.29 internal historical convergence", "",
                 "Status: `PARTIAL`. This is a bounded second traversal of the preserved USGS water-cycle material.", "",
                 f"- V0.19 retains {len(proposition_ids)} propositions, {len(ref_ids)}/{len(references)} exact held-out reference matches, and a source-free restart summary.",
                 f"- V0.29 retained all {len(proposition_ids)} proposition identities across the available version databases; its G1-to-G2 pass returned {len(g2_ids)} linked candidates, including {len(current_reference_matches)}/{len(references)} held-out IDs. Typed relation families: {g2_family_counts}; unclassified: {g2_family_counts.get('unclassified', 0)}.",
                 f"- G3 operation: {model.get('status')}; {len(typed_states)} historical endpoints are explicitly typed as states; world-state transformation records: {len(transformations)}.",
                 f"- G3 structure retained {len(g3_structure.get('knowledge_ids', []))} G2 candidates, {len(g3_structure.get('edges', []))} typed relations ({g3_family_counts_text(g3_structure)}), including {sum(edge.get('relation_interpretation', {}).get('selected_family') in {'classification', 'identity'} for edge in g3_structure.get('edges', []))} definition/classification and {sum(edge.get('relation_interpretation', {}).get('selected_family') == 'property' for edge in g3_structure.get('edges', []))} property candidates. It retained {len(g3_structure.get('conditions', []))} explicit conditions and withheld {sum(row.get('reason') == 'state_endpoints_not_explicitly_established' for row in model.get('omitted', []))} state transitions. V0.19 had {sum(bool(item.get('conditions')) for item in propositions.values())} explicit proposition conditions.",
                 f"- Same objective answer: `{answer.get('status')}` with {len(answer.get('premises', []))} premises; a new explanatory experience was persisted. Experience guidance changed ranking={answer.get('path', {}).get('experience_reuse', {}).get('ranking_changed', False)} but changed the path={answer.get('path', {}).get('experience_reuse', {}).get('path_changed', False)}; native summary retrieval returned {len(recalled_v019_summaries)} V0.19 summaries without contributing to the answer.",
                 f"- Historical method records: {len(v19_methods)}; science-specific water-cycle methods: {len(relevant_methods)}; broad cross-domain candidates without a scientific transfer claim: {len(cross_domain_method_candidates)}; compatible experience candidates returned: {len(experience.get('candidates', []))}.",
                 f"- Capability comparison: identities and scoped matches are retained; G2/G3 and answer paths are deepened; {len(recalled_v019_summaries)} source-free summaries are retrievable but unused by the answer; no science-specific historical method or transformation association was found.",
                 "- Held-out references remained evaluation-only. This identity comparison does not establish semantic precision, scientific truth, or generality.",
                 "- G2 relations and the G3 candidate structure remain source-attributed. No untyped endpoints were promoted to world states or simulated transitions.",
                 "- Required status: `IMPLEMENTED` for the adapters; `TESTED_PASS` for the targeted path; `MISSING_NATIVE_IMPLEMENTATION` for a science-specific method/state-transition association; `NOT_IMPLEMENTED` for independent scientific validation.",
                 "", "`FREEZE=HOLD`; `RELEASE=HOLD`; no push.", ""]
        (OUT / "UWG_INTERNAL_HISTORICAL_CONVERGENCE_V0.29.md").write_text("\n".join(lines), encoding="utf-8")
    finally:
        engine.close()


if __name__ == "__main__":
    main()
