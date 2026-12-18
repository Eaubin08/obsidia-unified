from __future__ import annotations

import pytest
import json
import threading
from urllib.request import Request, urlopen

from worldgraph import RuntimeEngine
from worldgraph.contracts import RelationRecord


def _chain(engine, prefix, domain, predicate="part_of"):
    ids=[f"{prefix}-{i}" for i in range(3)]
    for i,node_id in enumerate(ids):
        engine.store.put_node({"id":node_id,"label":f"{prefix} element {i}","record_type":"concept","domain":domain,"provenance_ids":[f"source-{prefix}"]},"concept")
    for i in range(2):
        engine.store.put_edge(RelationRecord(id=f"{prefix}-edge-{i}",subject_id=ids[i],object_id=ids[i+1],participants=[ids[i],ids[i+1]],predicate=predicate,epistemic_status="asserted_in_source",provenance_ids=[f"source-{prefix}"]))
    return ids


def test_v025_structures_are_extracted_by_reference_and_labeled_isomorphism_is_verified(tmp_path):
    engine=RuntimeEngine(tmp_path/"structure.sqlite3")
    try:
        left_ids=_chain(engine,"river","earth_science")
        right_ids=_chain(engine,"foodweb","biology")
        left=engine.public_api.structural("extract",record_ids=left_ids,depth=1,label="river network")
        right=engine.public_api.structural("extract",record_ids=right_ids,depth=1,label="food web")
        compared=engine.public_api.structural("compare",left_id=left["id"],right_id=right["id"])
        assert compared["status"]=="verified_labeled_graph_isomorphism"
        assert compared["mapping"] and compared["cross_domain"]
        assert compared["scientific_correspondence"]=="candidate_only"
        assert compared["method_transfer_authorized"] is False
        assert compared["left_invariants"]["edge_predicate_multiset"]==["part_of","part_of"]
        summary=engine.public_api.structural("summary_structure",structure_id=left["id"])
        transversal=engine.public_api.structural("summary_transversal",comparison=compared)
        assert summary["epistemic_status"]=="structural_description_candidate"
        assert "do not by themselves establish" in summary["summary"]
        assert transversal["method_transfer_authorized"] is False
    finally:
        engine.close()


def test_v025_topology_match_does_not_hide_relation_label_differences(tmp_path):
    engine=RuntimeEngine(tmp_path/"relation-labels.sqlite3")
    try:
        a=_chain(engine,"a","hydrology","flow_to")
        b=_chain(engine,"b","biology","interacts_with")
        left=engine.public_api.structural("extract",record_ids=a,depth=1)
        right=engine.public_api.structural("extract",record_ids=b,depth=1)
        exact=engine.public_api.structural("compare",left_id=left["id"],right_id=right["id"])
        topology=engine.public_api.structural("compare",left_id=left["id"],right_id=right["id"],preserve_edge_labels=False)
        assert exact["status"]=="topology_correspondence_relation_labels_differ"
        assert topology["status"]=="verified_topology_isomorphism"
        assert topology["identity_asserted"] is False
    finally:
        engine.close()


def test_v025_finds_labeled_subgraph_without_asserting_domain_equivalence(tmp_path):
    engine=RuntimeEngine(tmp_path/"subgraph.sqlite3")
    try:
        small_ids=_chain(engine,"small","biology","feeds_on")
        large_ids=_chain(engine,"large","ecology","feeds_on")
        extra="large-extra"
        engine.store.put_node({"id":extra,"label":"additional node","record_type":"concept","domain":"ecology","provenance_ids":["source-large"]},"concept")
        # Add an unrelated component so the host strictly contains the pattern.
        from worldgraph.contracts import RelationRecord
        engine.store.put_edge(RelationRecord(id="large-extra-edge",subject_id=large_ids[2],object_id=extra,participants=[large_ids[2],extra],predicate="part_of",epistemic_status="asserted_in_source",provenance_ids=["source-large"]))
        small=engine.public_api.structural("extract",record_ids=small_ids,depth=1)
        large=engine.public_api.structural("extract",record_ids=large_ids+[extra],depth=1)
        result=engine.public_api.structural("compare_subgraphs",left_id=small["id"],right_id=large["id"])
        assert result["status"]=="verified_labeled_subgraph_mapping"
        assert set(result["mapping"])==set(small_ids)
        assert result["scientific_equivalence"] is False
        assert result["method_transfer_authorized"] is False
    finally:
        engine.close()


def test_v025_builds_structures_from_stored_source_propositions_without_promoting_claims(tmp_path):
    engine=RuntimeEngine(tmp_path/"proposition-structure.sqlite3")
    try:
        for node_id,label in (("species-a","Species A"),("species-b","Species B")):
            engine.store.put_node({"id":node_id,"label":label,"record_type":"concept","domain":"biology","provenance_ids":["source-plos"]},"concept")
        prop={"id":"feeding-claim","subject_concept_id":"species-a","object_concept_id":"species-b","predicate":"feeds_on","domain":"biology","source_id":"source-plos","epistemic_status":"asserted_in_source","conditions":[],"parse_status":"candidate"}
        engine.store.put_node(prop,"semantic_proposition")
        structure=engine.public_api.structural("from_propositions",proposition_ids=["feeding-claim"])
        assert structure["epistemic_status"]=="extracted_structure_candidate"
        assert structure["edges"][0]["epistemic_status"]=="asserted_in_source"
        assert "source-plos" in structure["provenance_ids"]
        answer=engine.public_api.structural("answer",question="Species A feeds on Species B")
        assert answer["inference_performed"] is False
        assert answer["status"] in {"grounded_retrieval_only","abstention_insufficient_internal_evidence"}
    finally:
        engine.close()


def test_v025_structural_operation_is_available_through_cli(tmp_path, monkeypatch, capsys):
    from worldgraph.cli import main
    monkeypatch.setenv("WORLDGRAPH_DB",str(tmp_path/"cli.sqlite3"))
    main(["structural","parse_math",json.dumps({"expression":"sin(x)","conditions":["x real"]})])
    result=json.loads(capsys.readouterr().out)
    assert result["status"]=="explicit_expression_parsed_not_scientifically_validated"


def test_v025_structural_operation_is_available_through_http(tmp_path):
    from worldgraph.http_api import create_server
    engine=RuntimeEngine(tmp_path/"http.sqlite3")
    server=create_server(engine,host="127.0.0.1",port=0,enabled=True)
    thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
    try:
        body=json.dumps({"expression":"sqrt(x**2)","conditions":["x real"]}).encode()
        request=Request(f"http://127.0.0.1:{server.server_port}/v1/structural/parse-math",data=body,headers={"Content-Type":"application/json"},method="POST")
        with urlopen(request,timeout=5) as response:
            result=json.loads(response.read())
        assert result["status"]=="explicit_expression_parsed_not_scientifically_validated"
    finally:
        server.shutdown(); server.server_close(); thread.join(timeout=2); engine.close()


def test_v025_explicit_math_parser_allows_named_functions_without_name_inference(tmp_path):
    engine=RuntimeEngine(tmp_path/"math.sqlite3")
    try:
        parsed=engine.public_api.structural("parse_math",expression="sin(x) + sqrt(x**2)",conditions=["x is real"])
        assert parsed["status"]=="explicit_expression_parsed_not_scientifically_validated"
        assert parsed["functions"]==["sin"]
        assert parsed["interpretation_inferred_from_name"] is False
        with pytest.raises(ValueError):
            engine.public_api.structural("parse_math",expression="__import__('os').system('x')")
    finally:
        engine.close()


def test_v025_concept_characterization_does_not_promote_lexical_candidates(tmp_path):
    engine=RuntimeEngine(tmp_path/"concept.sqlite3")
    try:
        engine.store.put_node({"id":"lexical-candidate","label":"viscosity","definition":"Frequency-based concept candidate; meaning not inferred.","domain":"physics","epistemic_status":"candidate","context":{"disambiguation":"unresolved"},"provenance_ids":["source-1"]},"concept")
        result=engine.public_api.structural("characterize",concept_id="lexical-candidate")
        assert result["characterization_status"]=="lexical_candidate_uncharacterized"
        assert result["definition"] is None
        assert result["scientific_validation"]=="not_established"
    finally:
        engine.close()


def test_v025_transform_requires_a_bijection_and_preserves_topology(tmp_path):
    engine=RuntimeEngine(tmp_path/"transform.sqlite3")
    try:
        ids=_chain(engine,"transform","math")
        structure=engine.public_api.structural("extract",record_ids=ids,depth=1)
        transformed=engine.public_api.structural("transform",structure_id=structure["id"],mapping={ids[0]:ids[2],ids[1]:ids[1],ids[2]:ids[0]})
        assert transformed["invariants_preserved"] is True
        assert transformed["reversible"] is True
        with pytest.raises(ValueError):
            engine.public_api.structural("transform",structure_id=structure["id"],mapping={ids[0]:ids[1]})
    finally:
        engine.close()
