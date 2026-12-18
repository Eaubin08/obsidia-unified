"""V0.6 source lineage and transfer tests; all records here are synthetic fixtures."""
from __future__ import annotations

from worldgraph import RuntimeEngine, WorldGraphRequest
from worldgraph.contracts import AssertionRecord, EvidenceRecord, MethodRecord, SourceRecord, ConceptRecord
from worldgraph.runtime import RuntimeContext


def _source(engine, source_id, provider, group, parents=()):
    source=SourceRecord(id=source_id,uri=f"https://{source_id}.example/item",title=source_id,allowed=True,status="retrieved",provider=provider,independence_group=group,parent_source_ids=list(parents),source_role="primary",provenance_uncertainty=0.1)
    engine.store.put_node(source,"source")
    for parent in parents:
        from worldgraph.contracts import RelationRecord
        engine.store.put_edge(RelationRecord(subject_id=source_id,object_id=parent,participants=[source_id,parent],predicate="DERIVED_FROM",epistemic_status="asserted_in_source"))
    return source


def _assertion(engine, assertion_id, source, value, *, context=None, period=None, unit="m/s", subject="light in vacuum"):
    item=AssertionRecord(id=assertion_id,subject=subject,predicate="speed",object_value=value,unit=unit,period=period or {},context=context or {"measurement_scope":"vacuum","reference_frame":"SI","verification_method":"definition"},domain="physics",provenance_ids=[source.id])
    engine.store.put_node(item,"assertion")
    evidence=EvidenceRecord(id="evidence-"+assertion_id,claim_id=item.id,source_id=source.id,stance="asserted_in_source",context=item.context,object_value=value,unit=unit)
    engine.store.put_node(evidence,"evidence"); item.evidence_ids=[evidence.id]; engine.store.put_node(item,"assertion")
    return item


def test_v06_independent_compatible_sources_are_candidates_not_truth(tmp_path):
    engine=RuntimeEngine(tmp_path/"independent-agreement.sqlite3")
    try:
        a=_source(engine,"a","Institute A","group-a"); b=_source(engine,"b","Institute B","group-b")
        left=_assertion(engine,"claim-a",a,299792458); right=_assertion(engine,"claim-b",b,299792.458,unit="km/s")
        result=engine.public_api.confront_sources([left.id,right.id])
        item=result["comparisons"][0]
        assert item["classification"]=="AGREEMENT_CANDIDATE"
        assert item["source_independence"]["status"]=="independent_candidate"
        assert item["automatic_resolution"] is False and item["relation_id"]
        assert engine.store.get_relation(item["relation_id"])["predicate"]=="AGREEMENT_CANDIDATE"
    finally: engine.close()


def test_v06_contradiction_and_human_review_preserve_both_assertions(tmp_path):
    engine=RuntimeEngine(tmp_path/"contradiction.sqlite3")
    try:
        a=_source(engine,"a","Institute A","group-a"); b=_source(engine,"b","Institute B","group-b")
        left=_assertion(engine,"claim-a",a,299792458); right=_assertion(engine,"claim-b",b,299792400)
        result=engine.public_api.confront_sources([left.id,right.id]); item=result["comparisons"][0]
        assert item["classification"]=="CONTRADICTION_CANDIDATE"
        assert item["review_request_id"] and engine.store.get_review(item["review_request_id"])
        assert engine.store.get_node(left.id) and engine.store.get_node(right.id)
    finally: engine.close()


def test_v06_context_difference_is_not_mislabeled_as_contradiction(tmp_path):
    engine=RuntimeEngine(tmp_path/"context-difference.sqlite3")
    try:
        a=_source(engine,"a","Institute A","group-a"); b=_source(engine,"b","Institute B","group-b")
        left=_assertion(engine,"claim-a",a,9.80665,subject="Earth gravity",unit="m/s",context={"measurement_scope":"standard acceleration","reference_frame":"SI","verification_method":"definition"})
        right=_assertion(engine,"claim-b",b,9.82,subject="Earth gravity",unit="m/s",context={"measurement_scope":"mean surface acceleration","reference_frame":"SI","verification_method":"planetary model"})
        item=engine.public_api.confront_sources([left.id,right.id])["comparisons"][0]
        assert item["classification"]=="CONTEXT_DIFFERENCE"
        assert item["comparison"]["status"]=="context_difference"
    finally: engine.close()


def test_v06_known_upstream_dependency_blocks_independence_claim(tmp_path):
    engine=RuntimeEngine(tmp_path/"dependent-sources.sqlite3")
    try:
        upstream=_source(engine,"upstream","Institute A","group-a")
        dependent=_source(engine,"dependent","Institute B","group-b",[upstream.id])
        left=_assertion(engine,"claim-a",upstream,2); right=_assertion(engine,"claim-b",dependent,2)
        item=engine.public_api.confront_sources([left.id,right.id])["comparisons"][0]
        assert item["classification"]=="AGREEMENT_CANDIDATE"
        assert item["source_independence"]["status"]=="dependent"
        assert item["source_independence"]["independent_support_count"]==0
    finally: engine.close()


def test_v06_multisource_batch_skips_within_source_pairs(tmp_path):
    engine=RuntimeEngine(tmp_path/"skip-same-source.sqlite3")
    try:
        a=_source(engine,"a","Institute A","group-a"); b=_source(engine,"b","Institute B","group-b")
        left=_assertion(engine,"claim-a",a,1); same_source=_assertion(engine,"claim-a2",a,2); unrelated=_assertion(engine,"claim-b",b,3,subject="unrelated quantity")
        result=engine.public_api.confront_sources([left.id,same_source.id,unrelated.id])
        assert result["comparisons"]==[]
        assert result["skipped_same_source_pairs"]==1
        assert result["skipped_not_comparable_pairs"]==2
    finally: engine.close()


def test_v06_unparsed_symbolic_differences_are_not_contradictions():
    from worldgraph.verification import compare_assertions
    base={"id":"a","subject":"formula","predicate":"equals","object_value":"x/2","context":{"representation":"mathematical_notation"},"epistemic_status":"asserted_in_source"}
    result=compare_assertions(base,{**base,"id":"b","object_value":"x*0.5"})
    assert result["status"]=="insufficient_information"


def test_v06_method_retrieval_and_four_cross_domain_transfer_cases_share_graph(tmp_path):
    engine=RuntimeEngine(tmp_path/"method-transfer.sqlite3")
    try:
        source=_source(engine,"method","Laboratory Methods","lab-protocols")
        method=MethodRecord(id="calibration-method",label="Calibration measurement protocol",domain="physics",steps=["Calibrate the instrument","Record measurement uncertainty"],preconditions=["Instrument calibration is current","Sample matrix effects have been assessed"],assumptions=["Measurement units are standardized"],uncertainty=0.2,provenance_ids=[source.id])
        engine.store.put_node(method,"method")
        evidence=EvidenceRecord(id="transfer-evidence",claim_id=method.id,source_id=source.id,stance="supports",context={"method_id":method.id,"target_domain":"biology","transfer_compatibility":True})
        engine.store.put_node(evidence,"evidence")
        ctx=RuntimeContext(engine.store,"method-cases")
        # A: same-domain compatible.
        same=engine.registry.invoke("methods.select_transfer",ctx,{"query":"calibration measurement protocol","target_context":{"domain":"physics","established_conditions":method.preconditions,"validated_assumptions":method.assumptions}})
        assert same["status"]=="TRANSFER_CANDIDATE_COMPATIBLE"
        # B: cross-domain and partial because sample-matrix validity remains open.
        partial=engine.registry.invoke("methods.select_transfer",ctx,{"query":"calibration measurement protocol","target_context":{"domain":"biology","established_conditions":["Instrument calibration is current"],"validated_assumptions":["Measurement units are standardized"]}})
        assert partial["status"]=="TRANSFER_PARTIALLY_COMPATIBLE"
        assert "Sample matrix effects have been assessed" in partial["candidates"][0]["screen"]["missing_conditions"]
        # C: a contradicted precondition vetoes the candidate.
        incompatible=engine.registry.invoke("methods.select_transfer",ctx,{"query":"calibration measurement protocol","target_context":{"domain":"biology","established_conditions":method.preconditions,"validated_assumptions":method.assumptions,"contradicted_conditions":["Instrument calibration is current"],"domain_transfer_evidence":[evidence.id]}})
        assert incompatible["status"]=="TRANSFER_INCOMPATIBLE"
        # D: explicit, persisted, target-scoped transfer evidence allows a candidate only.
        compatible=engine.registry.invoke("methods.select_transfer",ctx,{"query":"calibration measurement protocol","target_context":{"domain":"biology","established_conditions":method.preconditions,"validated_assumptions":method.assumptions,"domain_transfer_evidence":[evidence.id]}})
        assert compatible["status"]=="TRANSFER_CANDIDATE_COMPATIBLE"
        assert compatible["candidates"][0]["relation_id"]
        assert engine.store.get_relation(compatible["candidates"][0]["relation_id"])
    finally: engine.close()


def test_v06_false_friend_keeps_distinct_concepts(tmp_path):
    engine=RuntimeEngine(tmp_path/"false-friend.sqlite3")
    try:
        source_a=_source(engine,"a","Physics Institute","physics-group")
        source_b=_source(engine,"b","Biology Institute","biology-group")
        left=ConceptRecord(id="cell-physics",label="cell",definition="A unit cell is a repeating geometric structure in a crystal lattice.",domain="physics",provenance_ids=[source_a.id])
        right=ConceptRecord(id="cell-biology",label="cell",definition="A living cell is the membrane-bounded basic unit of an organism.",domain="biology",provenance_ids=[source_b.id])
        engine.store.put_node(left,"concept"); engine.store.put_node(right,"concept")
        result=engine.public_api.compare_concepts(left.id,right.id)
        assert result["decision"]=="distinct_sense_candidate"
        assert result["automatic_merge"] is False
    finally: engine.close()


def test_v06_source_selection_prefers_a_new_declared_provider_group_without_fetching(tmp_path):
    engine=RuntimeEngine(tmp_path/"adaptive-sources.sqlite3",allowed_hosts={"alpha.example","beta.example"})
    try:
        engine.source_registry.register("alpha.example",provider="Publisher Alpha",independence_group="alpha",source_role="secondary")
        engine.source_registry.register("beta.example",provider="Publisher Beta",independence_group="beta",source_role="primary")
        cached=_source(engine,"cached","Publisher Alpha","alpha")
        cached.uri="https://alpha.example/calibration"; cached.title="calibration procedure"; cached.domain="physics"; engine.store.put_node(cached,"source")
        selected=engine.public_api.select_sources("calibration procedure","physics")
        beta=next(item for item in selected["allowlisted_provider_options"] if item["host"]=="beta.example")
        assert beta["independence_new_candidate"] is True
        proposed=engine.public_api.propose_search(question="calibration procedure",domain="physics",open_questions=["verify in another provider"],limit=1)
        assert proposed["searches"][0]["candidate_host"]=="beta.example"
        assert proposed["searches"][0]["fetch_performed"] is False
    finally: engine.close()


def test_v06_canonical_request_evaluates_transfer_in_shared_runtime(tmp_path):
    engine=RuntimeEngine(tmp_path/"canonical-transfer.sqlite3")
    try:
        source=_source(engine,"canonical-method","Engineering Handbook","engineering-handbook")
        method=MethodRecord(id="canonical-method-record",label="calibration procedure",domain="physics",steps=["calibrate","measure"],preconditions=["instrument calibrated"],assumptions=["units known"],provenance_ids=[source.id])
        engine.store.put_node(method,"method")
        response=engine.handle(WorldGraphRequest(query="calibration procedure",mode="transfer",context={"target_context":{"domain":"biology","established_conditions":["instrument calibrated"],"validated_assumptions":["units known"]}}))
        assert response.status=="ok"
        assert response.journey["runtime"]=="central" and response.journey["graph"]=="shared_sqlite"
        assert response.journey["acquisition_performed"] is False
        assert response.journey["method_transfer"]["status"]=="INSUFFICIENT_EVIDENCE"
        assert response.records[0]["id"]==method.id
    finally: engine.close()

