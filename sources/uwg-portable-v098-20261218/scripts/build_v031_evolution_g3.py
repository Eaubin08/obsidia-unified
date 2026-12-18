from __future__ import annotations

import json
from pathlib import Path
from worldgraph.runtime import RuntimeEngine, RuntimeContext


def main():
    engine = RuntimeEngine("artifacts/v0.31/uwg_v031_candidate.sqlite3")
    ctx = RuntimeContext(engine.store, "uwg-v031-openstax-evolution-g1-g2-g3")
    source_id = "d5e87510-9089-5853-ac47-1d96a34a68bd"
    if engine.store.node_kind(source_id) != "source":
        raise RuntimeError("The source-backed OpenStax evolution material is unavailable")
    g2 = engine.registry.invoke("semantic.g1_to_g2", ctx, {"source_id": source_id})
    typed = [item for item in g2.get("items", [])
             if item.get("record_type") == "semantic_knowledge_candidate"
             and item.get("relation_type")
             and not str(item.get("relation_type", "")).startswith("unclassified")]
    g3 = engine.registry.invoke("semantic.g2_to_g3", ctx, {
        "knowledge_ids": [item["id"] for item in typed[:80]],
        "label": "Source-grounded evolutionary population relation structure",
        "objective": "Population evolution, inherited variation, selection and changing populations",
        "max_relations": 60,
    }) if typed else {"status": "NO_CLASSIFIED_G2_RELATIONS", "graph_level_from": "G2", "graph_level_to": "G3"}
    report = {"status": "IMPLEMENTED", "source_id": source_id,
              "source_title": "OpenStax Biology 2e, Population Evolution",
              "g1_to_g2": {"status": g2.get("status"), "input_propositions": len(g2.get("items", [])),
                           "relation_families": g2.get("relation_families", {}),
                           "omitted_count": len(g2.get("omitted", [])),
                           "derived_nested_candidate_count": len(g2.get("derived_nested_candidates", []))},
              "g2_to_g3": {"status": g3.get("status"),
                           "structure_id": (g3.get("structure") or {}).get("id"),
                           "graph_level": (g3.get("structure") or {}).get("graph_level"),
                           "relation_count": len((g3.get("structure") or {}).get("edges", [])),
                           "source_ids": (g3.get("structure") or {}).get("provenance_ids", []),
                           "candidate_only": (g3.get("structure") or {}).get("model_is_not_the_real_phenomenon") is True,
                           "completeness": (g3.get("structure") or {}).get("completeness")}}
    Path("artifacts/v0.31/V0.31_EVOLUTION_G1_G2_G3.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    engine.close()
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
