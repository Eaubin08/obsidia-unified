from __future__ import annotations

import json
from pathlib import Path
from collections import Counter

from worldgraph.contracts import RelationRecord
from worldgraph.functional_expansion_v033 import OPERATIONS
from worldgraph.runtime import RuntimeContext, RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/v0.33"
DB = OUT / "uwg_v033_candidate.sqlite3"


def put(engine, rid, kind, **fields):
    value = {"id": rid, **fields}
    engine.store.put_node(value, kind)
    return value


def make_fixtures(engine):
    put(engine, "v033-fixture-source-1", "source", uri="https://example.invalid/a.json", title="Fixture source alpha", domain="fixture", allowed=True, status="retrieved", retrieved_at="2026-12-01T00:00:00+00:00", version="1", metadata={"source_policy": {"internal_reuse_allowed": True, "retention_allowed": True, "redistribution_allowed": False}})
    put(engine, "v033-fixture-source-2", "source", uri="https://example.invalid/a.json", title="Fixture source alpha", domain="fixture", allowed=True, status="retrieved", retrieved_at="2026-12-02T00:00:00+00:00", version="2", metadata={"source_policy": {"internal_reuse_allowed": True, "retention_allowed": True}})
    put(engine, "v033-fixture-doc", "document_segment", text="A process requires a condition.\n## Method\nObserve [2]. Equation $x+y=z$.", source_id="v033-fixture-source-1", source_locator="section:1", title="Fixture segment")
    put(engine, "v033-fixture-concept-a", "concept", label="process", definition="A fixture process", domain="fixture", properties=["condition"], necessary_properties=[{"path": "condition", "value": "present"}], provenance_ids=["v033-fixture-source-1"])
    put(engine, "v033-fixture-concept-b", "concept", label="condition", definition="A fixture condition", domain="fixture")
    put(engine, "v033-fixture-entity-a", "entity", label="fixture entity", record_type="fixture_object")
    put(engine, "v033-fixture-entity-b", "entity", label="fixture entity B", record_type="fixture_object")
    put(engine, "v033-fixture-entity-c", "entity", label="fixture entity C", record_type="fixture_object")
    put(engine, "v033-fixture-observation", "observation", record_type="observation", value=4.0, unit="m", provenance_ids=["v033-fixture-source-1"])
    put(engine, "v033-fixture-state", "world_state", record_type="world_state", variables={"x": {"value": 4, "unit": "m"}}, context={"fixture": True}, frame_id="fixture-frame", provenance_ids=["v033-fixture-source-1"])
    put(engine, "v033-fixture-phenomenon", "phenomenon", label="fixture phenomenon", domain="fixture")
    put(engine, "v033-fixture-system-a", "system", label="system A", interfaces=[{"name": "flow", "direction": "output", "type": "quantity"}])
    put(engine, "v033-fixture-system-b", "system", label="system B", interfaces=[{"name": "flow", "direction": "input", "type": "quantity"}])
    put(engine, "v033-fixture-path", "path", question="process condition", sources=["v033-fixture-source-1"], steps=["parse"], outcome="fixture outcome", verification="structural_only")
    put(engine, "v033-fixture-evidence", "evidence", claim_id="v033-fixture-claim", source_id="v033-fixture-source-1", excerpt="fixture evidence")
    put(engine, "v033-fixture-domain", "domain_schema_v032", record_type="domain_schema_v032", domain="fixture", version="1", properties=[{"name": "label", "value_type": "string"}], relations=[{"name": "related", "target_type": "fixture_object"}], types={})
    e1 = RelationRecord(id="v033-fixture-edge-1", subject_id="v033-fixture-entity-a", object_id="v033-fixture-entity-b", participants=["v033-fixture-entity-a", "v033-fixture-entity-b"], predicate="PART_OF", epistemic_status="candidate", provenance_ids=["v033-fixture-source-1"])
    e2 = RelationRecord(id="v033-fixture-edge-2", subject_id="v033-fixture-entity-b", object_id="v033-fixture-entity-c", participants=["v033-fixture-entity-b", "v033-fixture-entity-c"], predicate="CONTAINS", epistemic_status="candidate")
    e3 = RelationRecord(id="v033-fixture-edge-3", subject_id="v033-fixture-entity-c", object_id="v033-fixture-entity-a", participants=["v033-fixture-entity-c", "v033-fixture-entity-a"], predicate="RELATED_TO", epistemic_status="candidate")
    for edge in (e1, e2, e3): engine.store.put_edge(edge)


def payload(key):
    text = "# Heading\nA process requires a condition.\n## Method\nObserve [2]. Equation $x+y=z$.\n| a | b |\n|---|---|\n| 1 | 2 |"
    rec = {"id": "r1", "label": "A", "nested": {"value": 2}, "condition": "present"}
    concept = {"id": "v033-fixture-concept-a", "label": "process", "definition": "A fixture process", "domain": "fixture", "properties": ["condition"], "necessary_properties": [{"path": "condition", "value": "present"}]}
    state1 = {"variables": {"x": {"value": 2, "unit": "m"}}, "context": {"fixture": True}, "frame_id": "fixture-frame"}
    state2 = {"variables": {"x": {"value": 5, "unit": "m"}}, "context": {"fixture": True}, "frame_id": "fixture-frame"}
    values = {
        "format_detect": {"content": "{\"x\":1}", "filename": "f.json"}, "json_decode": {"text": "{\"x\":1}"},
        "csv_decode": {"text": "a,b\n1,2\n3,4"}, "xml_decode": {"text": "<root><x>1</x></root>"}, "jsonl_decode": {"text": "{\"x\":1}\n{\"x\":2}"},
        "field_paths": {"records": [rec]}, "schema_infer": {"records": [rec]}, "schema_map": {"record": rec, "mapping": {"label": "name", "nested.value": "amount"}},
        "schema_validate": {"records": [rec], "schema": {"required": ["label"], "properties": {"label": {"type": "string"}}}}, "pages": {"records": [1,2,3], "offset": 1, "limit": 1},
        "snap_diff": {"left": [{"id":"a","x":1}], "right": [{"id":"a","x":2},{"id":"b"}]}, "dup_groups": {"records": [{"x":1},{"x":1},{"x":2}]},
        "access_qual": {"source": {"allowed": True, "status":"retrieved", "metadata":{"source_policy":{"internal_reuse_allowed":True,"retention_allowed":True,"redistribution_allowed":False}}}},
        "structured_consume": {"content": "[{\"id\":\"a\",\"value\":1}]", "filename": "data.json"},
        "cache_query": {"query": "fixture alpha", "limit": 3}, "versions": {"source_ids": ["v033-fixture-source-1","v033-fixture-source-2"]}, "interpreted": {"source_id":"v033-fixture-source-1"},
        "domain_type": {"schema_id":"v033-fixture-domain","type_name":"object","properties":{"label":{"type":"string","required":True}}},
        "domain_validate": {"schema_id":"v033-fixture-domain","type_name":"object","record":{"label":"A","extra":1}},
        "domain_constraint": {"record":rec,"constraints":[{"path":"label","op":"eq","value":"A"}]},
        "domain_membership": {"record_id":"v033-fixture-entity-a","domain_ids":["v033-fixture-domain"]}, "domain_memberships":{"record_id":"v033-fixture-entity-a"},
        "domain_unknown": {"record":rec,"schema":{"properties":{"id":{},"label":{}}}},
        "domain_schema_compat": {"schema_ids":["v033-fixture-domain"]}, "domain_required":{"schema":{"properties":[{"name":"label","required":True}]},"record":{"label":"A"}},
        "domain_relation":{"schema_id":"v033-fixture-domain","relation_name":"related","subject":{"id":"a"},"object":{"id":"b","record_type":"fixture_object"}},
        "domain_projection":{"record_id":"v033-fixture-entity-a","schema_ids":["v033-fixture-domain"]},
        "doc_headings":{"text":text}, "doc_sections":{"text":text}, "doc_hierarchy":{"sections":[{"id":"s1","start":0},{"id":"s2","parent_id":"s1","start":1}]},
        "doc_crossrefs":{"text":text,"known_ids":["2"]}, "doc_citations":{"text":text}, "doc_tables":{"text":text}, "doc_equations":{"text":text},
        "doc_dependencies":{"text":text,"concept_map":{"A process":"a","a condition":"b"}}, "doc_summary":{"segments":[{"id":"s1","text":"fixture summary","source_id":"v033-fixture-source-1"}],"levels":["section","document"]},
        "doc_scope":{"text":text,"processed_spans":[[0,10],[10,len(text)]]}, "doc_reverse":{"query":"fixture"},
        "doc_comprehend":{"source_id":"v033-fixture-source-1","text":"A retrieved fixture process has a condition. The measured value is 4 m.","domain":"fixture"},
        "doc_sections_comprehend":{"source_id":"v033-fixture-source-1","text":"# First\nA measured fixture value is 4 m.\n# Second\nA process has a condition.","domain":"fixture"},
        "doc_citation_resolve":{"text":"(Alpha et al., 2024)"},
        "concept_validate":{"definition":concept}, "concept_property_roles":{"properties":[{"name":"condition","role":"necessary"},{"name":"x","role":"unknown"}]},
        "concept_requirements":{"concept":concept,"instance":{"condition":"present"}}, "concept_constituents":{"left":["a","b"],"right":["b","c"]},
        "concept_context":{"definitions":[{"id":"1","domain":"d"},{"id":"2","domain":"d"}]}, "concept_homonyms":{"concept_ids":["v033-fixture-concept-a","v033-fixture-concept-b"]},
        "concept_senses":{"concept_ids":["v033-fixture-concept-a","v033-fixture-concept-b"]}, "concept_generalize":{"specific":{"properties":["a","b"]},"general":{"properties":["a"]}},
        "concept_specialize":{"concept":concept,"conditions":[{"path":"condition","value":"present"}]}, "concept_diff":{"left":{"a":1},"right":{"a":2,"b":3}},
        "concept_dependencies":{"concept_id":"v033-fixture-concept-a","depth":2}, "concept_examples":{"concept":concept,"examples":[{"condition":"present"}]},
        "concept_counterexample":{"concept":concept,"case":{"condition":"absent"}}, "concept_revise":{"concept_id":"v033-fixture-concept-a","changes":{"definition":"Revision candidate"},"evidence_ids":["v033-fixture-evidence"]},
        "concept_characterize":{"concept_id":"v033-fixture-concept-a"}, "concept_extract":{"source_id":"v033-fixture-source-1","text":"A process has a condition and a structure.","domain":"fixture"},
        "rel_validate":{"relation":{"subject_id":"a","object_id":"b","predicate":"related_to","epistemic_status":"candidate"}}, "rel_inverse":{"relation_id":"v033-fixture-edge-1"},
        "rel_adjacency":{"record_ids":["v033-fixture-entity-a","v033-fixture-entity-b","v033-fixture-entity-c"]}, "rel_path":{"source_id":"v033-fixture-entity-a","target_id":"v033-fixture-entity-c","depth":3},
        "rel_reverse_path":{"target_id":"v033-fixture-entity-c","depth":3}, "rel_compat":{"relations":[{"id":"a","predicate":"p","conditions":[1]},{"id":"b","predicate":"p","conditions":[1]}]},
        "rel_compose":{"edge_ids":["v033-fixture-edge-1","v033-fixture-edge-2"],"rule":{"allowed_input_predicates":["PART_OF","CONTAINS"],"output_predicate":"HAS_NESTED_PART"},"conditions":[{"fixture":True}]},
        "rel_conditions":{"relation":{"conditions":[{"path":"fixture","value":True}]},"context":{"fixture":True}}, "rel_temporal":{"left":{"frame_id":"f","start":1,"end":2},"right":{"frame_id":"f","start":3,"end":4}},
        "rel_partwhole":{"edges":[{"id":"e","subject_id":"a","object_id":"a","predicate":"PART_OF"}]}, "rel_reciprocity":{"relation_id":"v033-fixture-edge-1"},
        "rel_cycles":{"record_ids":["v033-fixture-entity-a","v033-fixture-entity-b","v033-fixture-entity-c"],"depth":4},
        "rel_invariants":{"left_ids":["v033-fixture-entity-a","v033-fixture-entity-b"],"right_ids":["v033-fixture-entity-b","v033-fixture-entity-c"]},
        "rel_evidence":{"relation":{"id":"v033-fixture-edge-1","evidence_ids":["v033-fixture-evidence"],"provenance_ids":["missing-fixture"]}},
        "rel_extract_source":{"source_id":"v033-fixture-source-1","text":"A process is related to a condition.","domain":"fixture"},
        "state_validate":{"state":state1}, "state_compare":{"left":state1,"right":state2}, "state_delta":{"left":state1,"right":state2},
        "transition_validate":{"transition":{"source_state_id":"a","target_state_id":"b","transformation":"set"}},
        "transition_project":{"state":state1,"assignments":{"y":{"value":3,"unit":"s"}},"conditions":[{"path":"variables.y.value","value":3}]},
        "phenomenon_decompose":{"phenomenon_id":"v033-fixture-phenomenon","components":[{"record_id":"v033-fixture-entity-a"},{"record_id":"missing"}]},
        "system_compose":{"subsystem_ids":["v033-fixture-system-a","v033-fixture-system-b"]},
        "system_interfaces":{"left":{"interfaces":[{"name":"flow","direction":"output","type":"quantity"}]},"right":{"interfaces":[{"name":"flow","direction":"input","type":"quantity"}]}},
        "interaction_record":{"participants":["v033-fixture-entity-a","v033-fixture-entity-b"],"interaction":{"type":"contact"}},
        "feedback_classify":{"edge_ids":["v033-fixture-edge-1","v033-fixture-edge-2","v033-fixture-edge-3"]},
        "observation_attach":{"observation_id":"v033-fixture-observation","state_id":"v033-fixture-state"}, "world_describe":{"record_id":"v033-fixture-entity-a"},
        "property_compare":{"left":{"x":{"value":1,"unit":"m"}},"right":{"x":{"value":2,"unit":"m"}},"property_paths":["x"]},
        "state_from_observation":{"observation_id":"v033-fixture-observation","frame_id":"fixture-frame"},
        "field_project":{"record":rec,"field_paths":["id","nested.value","absent"]},
        "edges_reify":{"edges":[{"id":"e1","subject_id":"a","object_id":"b","predicate":"related_to"}]},
        "loss_assess":{"source":{"a":1,"b":{"c":2}},"transformed":{"a":1}},
        "transform_compose":{"record":{"a":1,"b":2},"transformations":[{"type":"rename","from":"a","to":"x"},{"type":"drop","field":"b"}]},
        "transform_compare":{"left":{"input_type":"a","output_type":"b"},"right":{"input_type":"a","output_type":"b"}},
        "representation_expand":{"record":{"ref":"v033-fixture-entity-a"},"reference_paths":["ref"],"depth":1},
        "representation_filter":{"records":[rec,{"id":"r2","label":"B"}],"predicates":[{"path":"label","op":"eq","value":"A"}]},
        "representation_jsonld":{"records":[rec],"context":{"label":"https://schema.org/name"}},
        "path_reuse":{"query":"fixture process"}, "path_coverage":{"path_id":"v033-fixture-path"},
        "patrimony_bundle":{"record_ids":["v033-fixture-entity-a"],"depth":1},
        "domain_ingest":{"schema_id":"v033-fixture-domain","type_name":"object","record":{"label":"fixture instance"}},
    }
    return values


def main():
    engine = RuntimeEngine(":memory:")
    context = RuntimeContext(engine.store, "v033-isolated-functional-exercise")
    make_fixtures(engine)
    payloads = payload("")
    receipts = []
    try:
        for _family, key, name, _description, _contract in OPERATIONS:
            try:
                payload_value = payloads.get(key, {})
                if key == "patrimony_restore":
                    bundle = engine.registry.invoke("patrimony.bundle.build_v033", context, {"record_ids": ["v033-fixture-entity-a"], "depth": 0})
                    payload_value = {"bundle": bundle}
                if key == "transition_from_states":
                    state = engine.store.db.execute("SELECT payload FROM nodes WHERE kind='world_state_v033' ORDER BY rowid DESC LIMIT 1").fetchone()
                    source_state = json.loads(state[0]) if state else {"id":"v033-fixture-state"}
                    payload_value = {"source_state_id":source_state["id"],"target_state_id":"v033-fixture-state"}
                result = engine.registry.invoke(name, context, payload_value)
                if not isinstance(result, dict) or not result:
                    raise AssertionError("capability must return a non-empty structured result")
                checks = {
                    "structured_consume": lambda x: x.get("status") == "STRUCTURED_CONTENT_CONSUMED" and x.get("candidate_schema") is not None,
                    "doc_comprehend": lambda x: bool(x.get("summary_id")) and bool(x.get("content_coverage")),
                    "doc_sections_comprehend": lambda x: x.get("sections_processed", 0) > 0,
                    "doc_citation_resolve": lambda x: "unresolved" in x,
                    "concept_extract": lambda x: bool(x.get("status")) and "concept_ids" in x,
                    "rel_extract_source": lambda x: bool(x.get("status")) and "proposition_ids" in x,
                    "rel_compose": lambda x: x.get("status") == "CANDIDATE_COMPOSED" and bool(x.get("relation", {}).get("input_edge_ids")),
                    "domain_ingest": lambda x: x.get("status") == "PERSISTED" and x.get("instance", {}).get("schema_version") == "1",
                    "state_from_observation": lambda x: x.get("status") == "PERSISTED" and x.get("state", {}).get("source_observation_ids"),
                    "transition_from_states": lambda x: x.get("status") == "PERSISTED_CANDIDATE" and x.get("transition", {}).get("causal_mechanism_established") is False,
                    "patrimony_restore": lambda x: x.get("bundle_hash_verified") is True,
                    "edges_reify": lambda x: x.get("count") == 1 and x.get("relations", [{}])[0].get("source_edge_id") == "e1",
                }
                check_result = checks[key](result) if key in checks else True
                if not check_result: raise AssertionError(f"operation-specific contract assertion failed for {key}")
                status = result.get("status", "EXECUTED") if isinstance(result, dict) else "EXECUTED"
                receipts.append({"capability": name, "family": _family, "status": status, "contract_check": "TESTED_PASS", "fixture_mode": "synthetic_isolated_graph", "output_type": type(result).__name__, "output_keys": sorted(result.keys()) if isinstance(result, dict) else []})
            except Exception as exc:
                receipts.append({"capability": name, "family": _family, "status": "TESTED_FAIL", "fixture_mode": "synthetic_isolated_graph", "error": f"{type(exc).__name__}: {exc}"})
    finally:
        engine.close()
    composition_specs = {
        "source.structured.consume_v033": ["format.detect", "format.decode", "schema.infer"],
        "document.comprehend.source_v033": ["content.segment_mixed", "content.comprehend"],
        "document.comprehend.sections_v033": ["document.sections.segment", "content.comprehend(section*)"],
        "document.citations.resolve_cached_v033": ["document.citations.extract", "persisted.source.lookup"],
        "concept.extract.from_source_v033": ["content.comprehend", "candidate.concept.selection"],
        "relation.extract.from_source_v033": ["content.comprehend", "candidate.relation.retrieval"],
        "relation.compose.execute_v033": ["graph.edge.connectivity", "declared.composition.rule"],
        "domain.record.ingest_v033": ["domain.schema.validate", "shared.graph.persist"],
        "world.state.from_observation_v033": ["observation.field.extract", "state.representation.persist"],
        "world.transition.from_states_v033": ["world.state.delta.compute", "transition.candidate.persist"],
        "patrimony.bundle.restore_v033": ["bundle.sha256.verify", "idempotent.node.restore"],
        "representation.edges.reify_v033": ["edge.endpoint.validate", "relation.node.persist"],
    }
    comp_rows=[]
    for cap,steps in composition_specs.items():
        receipt=next((x for x in receipts if x["capability"]==cap),None)
        comp_rows.append({"capability":cap,"steps":steps,"status":"EXECUTED" if receipt and receipt.get("contract_check")=="TESTED_PASS" else "FAILED","fixture_mode":"synthetic_isolated_graph"})
    failures=[x for x in receipts if x.get("status")=="TESTED_FAIL"]
    summary = {"version":"V0.33","status":"PARTIAL" if failures else "EXERCISED","new_capability_ids":[x[2] for x in OPERATIONS],"new_capabilities_exercised":len(receipts),"contract_smoke_checks_passed":sum(x.get("contract_check")=="TESTED_PASS" for x in receipts),"synthetic_data_used":True,"scientific_truth_claimed":False,"functional_compositions":comp_rows,"functional_composition_count":sum(x["status"]=="EXECUTED" for x in comp_rows),"receipts":receipts,"outcomes":dict(Counter(x["status"] for x in receipts))}
    (OUT/"UWG_V0.33_EXECUTION_RECEIPTS.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"status":summary["status"],"exercised":len(receipts),"outcomes":summary["outcomes"],"failures":[x for x in receipts if x["status"]=="TESTED_FAIL"]},ensure_ascii=True))


if __name__ == "__main__":
    main()
