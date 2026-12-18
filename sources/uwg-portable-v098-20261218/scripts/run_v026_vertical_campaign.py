"""Exercise V0.26 vertical pathways on the isolated V0.26 candidate graph."""
from __future__ import annotations

import json
import sqlite3
import time
from pathlib import Path

from worldgraph import RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "artifacts/v0.26/uwg_v026_candidate.sqlite3"
OUT = ROOT / "artifacts/v0.26"
USGS_SOURCE = "21e04603-d57f-53b6-b1ff-c18fe42f1f46"
SYMPY_SOURCE = "4360bf02-507d-5905-81c4-e0e0667fd849"


def main():
    started = time.perf_counter()
    engine = RuntimeEngine(DB)
    trace = {"status": "in_progress", "candidate_db": str(DB.relative_to(ROOT)), "steps": [], "limitations": []}
    try:
        # The source campaign has already acquired this item through the canonical
        # runtime. Select only proposition IDs from that source.
        rows = engine.store.db.execute(
            "SELECT payload FROM nodes WHERE kind='semantic_proposition' AND json_extract(payload,'$.source_id')=? ORDER BY id",
            (USGS_SOURCE,),
        ).fetchall()
        props = [json.loads(row[0]) for row in rows]
        g2 = engine.public_api.vertical_cognition("g1_to_g2", proposition_ids=[p["id"] for p in props]) if props else {"items": [], "omitted": []}
        trace["steps"].append({"transition": "G1_to_G2", "source_id": USGS_SOURCE, "input_propositions": len(props), "result": g2})

        concept_ids = []
        for p in props:
            label = str(p.get("subject", "")).casefold()
            if label in {"condensation", "evaporation", "precipitation", "runoff"} and p.get("subject_concept_id"):
                concept_ids.append(p["subject_concept_id"])
        characterizations = []
        for cid in dict.fromkeys(concept_ids):
            characterizations.append(engine.public_api.vertical_cognition("characterize", concept_id=cid))
        trace["steps"].append({"operation": "concept.characterize_from_evidence", "results": characterizations})

        source_prop_by_id = {p["id"]: p for p in props}
        pronouns = {"it", "they", "them", "who", "whom", "which", "this", "that", "these", "those"}
        usable = [x for x in g2["items"] if x["relation_type"] in {
            "phase_transition_candidate", "flow_relation_candidate", "precipitation_transition_candidate", "causal_relation_candidate"
        } and x.get("source_parse_status") == "candidate"
            and str(x.get("surface_subject", "")).casefold() not in pronouns
            and str(source_prop_by_id.get(x["source_proposition_id"], {}).get("object_value", "")).casefold() not in pronouns
            and not str(x.get("surface_subject", "")).casefold().startswith(("overview", "this section"))]
        g3 = engine.public_api.vertical_cognition("g2_to_g3", knowledge_ids=[x["id"] for x in usable[:100]], label="USGS water-cycle relations") if usable else {"status": "no_usable_relations"}
        trace["steps"].append({"transition": "G2_to_G3", "selection_rule": "source-specific relations with explicitly mapped phase, flow, precipitation, or causal predicate; no inferred edges", "input_relations": len(usable), "result": g3})
        if g3.get("structure"):
            explanation = engine.public_api.vertical_cognition("explain", structure_id=g3["structure"]["id"])
            trace["steps"].append({"operation": "summary.explain_g3", "result": explanation})
            answer = engine.public_api.vertical_cognition("answer", question="What relations link condensation and the water cycle?", limit=10)
            trace["steps"].append({"operation": "knowledge.answer_composed", "result": answer})
        else:
            trace["limitations"].append("No water-cycle G3 structure could be built from mapped source-linked relation candidates.")

        expressions = engine.public_api.vertical_cognition(
            "segment_mixed",
            source_id=SYMPY_SOURCE,
            text="expr = x ** 2 / exp ( x ) >>> expr\nexpr = exp ( sin ( x )) >>> expr",
        )
        math_fragments = [x for x in expressions["fragments"] if x["type"] == "mathematical_expression_candidate"]
        math_runs = [engine.public_api.vertical_cognition("execute_math", expression_id=x["id"], variable="x") for x in math_fragments]
        trace["steps"].append({"operation": "content.segment_mixed_to_method.execute", "segmentation": expressions, "executions": math_runs})
        trace["limitations"].extend([
            "Parser-produced semantic records remain candidates and retain their source parse status; no independent scientific validation was performed.",
            "The PLOS article abstracts describe food-web research and database scope but do not expose a complete interaction edge list in the acquired text; no food-web edges were fabricated.",
            "A composition selected from text-derived math demonstrates safe symbolic execution, not that the source document's broader mathematical interpretation is scientifically applicable.",
        ])
        trace["status"] = "EXERCISED_PARTIAL"
        trace["vertical_path_elapsed_seconds"] = round(time.perf_counter() - started, 3)
    finally:
        engine.close()
    (OUT / "VERTICAL_CAMPAIGN_TRACE_V0.26.json").write_text(json.dumps(trace, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": trace["status"], "step_count": len(trace["steps"]), "limitations": trace["limitations"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
