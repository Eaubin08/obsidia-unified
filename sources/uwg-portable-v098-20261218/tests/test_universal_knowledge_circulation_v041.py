from __future__ import annotations

import json

from worldgraph.runtime import RuntimeEngine, RuntimeContext
from worldgraph.universal_knowledge_circulation_v041 import SPECS


def _edge(store, subject, predicate, obj, provenance=()):
    store.put_edge({"id": f"{subject}:{predicate}:{obj}", "subject_id": subject, "object_id": obj,
                    "predicate": predicate, "epistemic_status": "reported",
                    "provenance_ids": list(provenance), "evidence_ids": [], "context": {}})


def test_v041_registers_new_operators_without_changing_v040_contracts():
    engine = RuntimeEngine(":memory:")
    try:
        names = {x["name"] for x in engine.registry.descriptors()}
        assert len(SPECS) == 6
        assert sum(name.endswith("_v040") for name in names) == 14
        assert sum(name.endswith("_v041") for name in names) == 6
        assert len(names) >= 1076
    finally:
        engine.close()


def test_circulation_and_connection_candidates_use_persisted_paths_only():
    engine = RuntimeEngine(":memory:")
    ctx = RuntimeContext(engine.store, "v041-circulation-test")
    try:
        nodes = [
            ({"id": "p", "label": "Water cycle", "domain": "hydrology", "provenance_ids": ["s"]}, "phenomenon"),
            ({"id": "c", "label": "Water cycle", "definition": "A process involving water", "domain": "hydrology", "provenance_ids": ["s"]}, "concept"),
            ({"id": "m", "label": "Observe water", "prerequisites": ["water sample"], "domain": "hydrology", "provenance_ids": ["s"]}, "method"),
            ({"id": "s", "label": "Open source record", "domain": "hydrology"}, "source"),
            ({"id": "ev", "label": "Evidence record", "domain": "hydrology"}, "evidence"),
        ]
        for record, kind in nodes:
            engine.store.put_node(record, kind)
        _edge(engine.store, "p", "HAS_CONCEPT", "c", ["s"])
        _edge(engine.store, "c", "SUPPORTED_BY", "ev", ["s"])
        _edge(engine.store, "ev", "DOCUMENTED_IN", "s", ["s"])
        _edge(engine.store, "m", "METHOD_FOR", "p", ["s"])
        bundle = engine.registry.invoke("knowledge.circulation.resolve_v041", ctx,
                                        {"record_id": "p", "depth": 2, "edge_budget": 100, "page_size": 10})
        assert all(bundle["forms"][name] for name in ("world", "conceptual", "methodological", "paths"))
        assert bundle["business_status"] == "STRUCTURAL_RESULT_COMPLETE"
        assert bundle["semantic_question_resolved"] is False
        assert len(bundle["evidence_relations"]) >= 3
        discovered = engine.registry.invoke("knowledge.connections.discover_v041", ctx,
                                             {"anchor_ids": ["p", "c"], "depth": 2, "edge_budget": 100})
        assert discovered["asserted_relations"] == 0
        assert all(x["relation_asserted"] is False and x["semantic_equivalence_established"] is False
                   for x in discovered["connection_candidates"])
    finally:
        engine.close()


def test_gap_job_resumes_cursor_and_keeps_semantic_question_open():
    engine = RuntimeEngine(":memory:")
    ctx = RuntimeContext(engine.store, "v041-gap-resume-test")
    try:
        for i in range(12):
            engine.store.put_node({"id": f"n{i:02}", "label": f"hydrology water item {i}",
                                   "domain": "hydrology"}, "concept" if i % 2 else "phenomenon")
        first = engine.registry.invoke("knowledge.gap.close.local_v041", ctx,
                                       {"query": "hydrology water", "required_forms": ["world", "conceptual"],
                                        "page_size": 2, "scan_pages": 1, "edge_budget": 100})
        second = engine.registry.invoke("knowledge.gap.close.local_v041", ctx,
                                        {"job_id": first["job_id"], "page_size": 2, "scan_pages": 1,
                                         "edge_budget": 100})
        assert second["resumed_from_prior_cursor"] is True
        assert second["newly_scanned_rowid_after"] > first["newly_scanned_rowid_after"]
        assert second["semantic_question_resolved"] is False
        saved = engine.store.db.execute("SELECT payload FROM jobs WHERE id=?", (first["job_id"],)).fetchone()
        assert saved and json.loads(saved[0])["semantic_question_resolved"] is False
    finally:
        engine.close()
