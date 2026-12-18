"""V0.7 alignment/revision tests use synthetic passages unless marked live."""
from __future__ import annotations

from worldgraph import RuntimeEngine,WorldGraphRequest
from worldgraph.contracts import AssertionRecord,ConceptRecord,EvidenceRecord,SourceRecord
from worldgraph.semantic_alignment import extract_measurement_assertions,normalize_quantity
from worldgraph.verification import compare_assertions


def _source(engine,key,provider,group,domain="physics"):
    record=SourceRecord(id=key,uri=f"https://{key}.example/source",title=key,domain=domain,allowed=True,status="retrieved",provider=provider,independence_group=group,source_role="primary",content_hash=key)
    engine.store.put_node(record,"source")
    return record


def test_v07_affine_temperature_conversion_aligns_different_phrasings_with_passages():
    left_source=SourceRecord(id="water-left",uri="https://left.example/",content_hash="left",domain="physics")
    right_source=SourceRecord(id="water-right",uri="https://right.example/",content_hash="right",domain="physics")
    left=extract_measurement_assertions("The boiling point of pure water is 100 \u00b0C at standard pressure.",left_source,"physics","sentence:1")[0]
    right=extract_measurement_assertions("Pure water has a boiling point of 373.15 K at standard pressure.",right_source,"physics","sentence:1")[0]
    assert left.canonical_subject_candidate==right.canonical_subject_candidate=="water"
    assert left.source_excerpt and right.source_excerpt
    result=compare_assertions(left.model_dump(),right.model_dump())
    assert result["status"]=="agreement_candidate"
    assert result["normalization"]["left"]["normalized_value"]==result["normalization"]["right"]["normalized_value"]==373.15
    assert result["automatic_resolution"] is False


def test_v07_unit_normalization_preserves_original_and_rejects_dimensions():
    normalized=normalize_quantity(2.5,"km")
    assert normalized["original_value"]==2.5 and normalized["original_unit"]=="km"
    assert normalized["normalized_value"]==2500 and normalized["normalized_unit"]=="m"
    base={"id":"a","subject":"distance","predicate":"length","object_value":1,"unit":"m","domain":"physics","epistemic_status":"asserted_in_source"}
    incompatible=compare_assertions(base,{**base,"id":"b","unit":"s"})
    assert incompatible["status"]=="unit_difference"


def test_v07_explicit_tolerance_is_symmetric_and_recorded():
    policy={"absolute":0.2,"relative":0.0,"basis":"instrument tolerance from protocol"}
    base={"id":"a","subject":"distance","predicate":"length","object_value":1000,"unit":"m","domain":"physics","epistemic_status":"asserted_in_source","context":{"comparison_tolerance":policy}}
    other={**base,"id":"b","object_value":1.0001,"unit":"km"}
    result=compare_assertions(base,other)
    assert result["status"]=="agreement_candidate"
    assert result["normalization"]["tolerance"]["basis"]==policy["basis"]
    mismatch=compare_assertions(base,{**other,"context":{}})
    assert mismatch["status"]=="insufficient_information"


def test_v07_different_radius_definitions_are_context_difference_not_conflict():
    source_a=SourceRecord(id="nasa",uri="https://nasa.example",content_hash="nasa",domain="earth science")
    source_b=SourceRecord(id="usgs",uri="https://usgs.example",content_hash="usgs",domain="earth science")
    a=extract_measurement_assertions("Equatorial radius (km) 6378.137",source_a,"earth science","table:equatorial")[0]
    b=extract_measurement_assertions("The Authalic mean radius (Ar) of the earth: 6371.0072 km.",source_b,"earth science","sentence:1")[0]
    result=compare_assertions(a.model_dump(),b.model_dump())
    assert result["status"]=="context_difference"
    assert "radius_definition" in result["differing_fields"]


def test_v07_source_confrontation_aligns_cross_formulation_and_persists_evidence_relation(tmp_path):
    engine=RuntimeEngine(tmp_path/"alignment.sqlite3")
    try:
        left_source=_source(engine,"left","NIST","nist"); right_source=_source(engine,"right","BIPM","bipm")
        left=extract_measurement_assertions("The speed of light in vacuum is 299 792 458 m/s.",left_source,"physics","sentence:1")[0]
        right=extract_measurement_assertions("The speed of light in vacuum c is 299 792 458 m s-1.",right_source,"physics","sentence:1")[0]
        for item,source in ((left,left_source),(right,right_source)):
            engine.store.put_node(item,"assertion")
            proof=EvidenceRecord(id="proof-"+item.id,claim_id=item.id,source_id=source.id,excerpt=item.source_excerpt,locator=item.location["locator"],stance="asserted_in_source",subject=item.subject,predicate=item.predicate,object_value=item.object_value,unit=item.unit)
            engine.store.put_node(proof,"evidence"); item.evidence_ids.append(proof.id); engine.store.put_node(item,"assertion")
        result=engine.public_api.confront_sources([left.id,right.id])["comparisons"][0]
        assert result["classification"]=="AGREEMENT_CANDIDATE"
        assert result["alignment"]["decision"]=="EQUIVALENCE_CANDIDATE"
        assert result["source_independence"]["status"]=="independent_candidate"
        edge=engine.store.get_relation(result["relation_id"])
        assert edge and edge["evidence_ids"] and edge["context"]["independent_truth_claimed"] is False
    finally: engine.close()


def test_v07_false_subject_or_unknown_domain_is_not_aligned():
    left={"id":"a","subject":"water","predicate":"boiling_temperature","domain":"physics","epistemic_status":"asserted_in_source","object_value":100,"unit":"C"}
    wrong={**left,"id":"b","subject":"iron"}
    assert compare_assertions(left,wrong)["status"]=="not_comparable"
    unknown={**left,"id":"c","subject":"liquid water","domain":"unknown"}
    assert compare_assertions(left,unknown)["status"]=="insufficient_information"


def test_v07_revision_candidate_preserves_original_and_history(tmp_path):
    engine=RuntimeEngine(tmp_path/"revision.sqlite3")
    try:
        source=_source(engine,"revision-source","Lab","lab")
        original=AssertionRecord(id="original",subject="water",predicate="boiling_temperature",object_value=100,unit="\u00b0C",domain="physics",canonical_subject_candidate="water",source_excerpt="old passage",provenance_ids=[source.id])
        engine.store.put_node(original,"assertion")
        evidence=EvidenceRecord(id="revision-evidence",claim_id=original.id,source_id=source.id,stance="supports",excerpt="new source passage")
        engine.store.put_node(evidence,"evidence")
        result=engine.public_api.propose_revision(original.id,{"object_value":99.5},"New source reports a contextual value.",[evidence.id])
        assert result["applied"] is False
        assert result["candidate"]["epistemic_status"]=="revision_candidate"
        assert result["candidate"]["source_excerpt"]=="new source passage"
        assert result["candidate"]["provenance_ids"]==[source.id]
        assert engine.store.get_node(original.id)["object_value"]==100
        assert engine.store.get_node(result["candidate"]["id"])["object_value"]==99.5
        assert engine.store.db.execute("SELECT count(*) FROM revisions WHERE id=?",(result["revision"]["id"],)).fetchone()[0]==1
        assert engine.store.get_relation(result["relation_id"])["predicate"]=="REVISION_PROPOSES"
    finally: engine.close()


def test_v07_canonical_modes_share_runtime_and_forbid_embedded_acquisition(tmp_path):
    engine=RuntimeEngine(tmp_path/"modes.sqlite3")
    try:
        source=_source(engine,"mode-source","NIST","nist")
        claim=AssertionRecord(id="claim",subject="speed of light in vacuum",predicate="speed",object_value=299792458,unit="m/s",domain="physics",canonical_subject_candidate="speed_of_light_in_vacuum",provenance_ids=[source.id])
        engine.store.put_node(claim,"assertion")
        response=engine.handle(WorldGraphRequest(query="align two claims",mode="align",context={"left_id":"claim","right_id":"claim"}))
        assert response.status=="ok" and response.journey["runtime"]=="central" and response.journey["graph"]=="shared_sqlite"
        denied=engine.handle(WorldGraphRequest(query="align",mode="align",source_urls=["https://nssdc.gsfc.nasa.gov"],context={"left_id":"claim","right_id":"claim"}))
        assert denied.status=="error"
    finally: engine.close()


def test_v07_concept_alignment_never_merges_records(tmp_path):
    engine=RuntimeEngine(tmp_path/"concept-alignment.sqlite3")
    try:
        source_a=_source(engine,"concept-a","Physics Institute","physics-group","physics")
        source_b=_source(engine,"concept-b","Biology Institute","biology-group","biology")
        left=ConceptRecord(id="cell-physics",label="cell",definition="A unit cell is a repeating geometric structure in a crystal lattice.",domain="physics",provenance_ids=[source_a.id])
        right=ConceptRecord(id="cell-biology",label="cell",definition="A living cell is the membrane-bounded basic unit of an organism.",domain="biology",provenance_ids=[source_b.id])
        engine.store.put_node(left,"concept"); engine.store.put_node(right,"concept")
        result=engine.public_api.align_concepts(left.id,right.id)
        assert result["decision"]!="EQUIVALENCE_CANDIDATE"
        assert result["automatic_merge"] is False
        assert engine.store.get_node(left.id) and engine.store.get_node(right.id)
    finally: engine.close()


def test_v07_http_revision_history_route_is_available_on_optional_loopback_api(tmp_path):
    import json,threading,urllib.request
    from worldgraph.http_api import create_server
    engine=RuntimeEngine(tmp_path/"http-revisions.sqlite3")
    engine.store.put_node(AssertionRecord(id="http-claim",subject="water",predicate="boiling_temperature",object_value=100,unit="C",domain="physics"),"assertion")
    server=create_server(engine,host="127.0.0.1",port=0,enabled=True)
    thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
    try:
        request=urllib.request.Request(f"http://127.0.0.1:{server.server_port}/v1/assertions/revisions?record_id=http-claim",method="GET")
        with urllib.request.urlopen(request,timeout=3) as response:
            assert response.status==200
            assert json.load(response)=={"record_id":"http-claim","revisions":[]}
    finally:
        server.shutdown(); server.server_close(); thread.join(timeout=3); engine.close()
