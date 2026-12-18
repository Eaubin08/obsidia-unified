"""V0.5 cumulative reuse tests. The transport fixture is synthetic, not web access."""
from __future__ import annotations

import hashlib

from worldgraph import RuntimeEngine, WorldGraphRequest
from worldgraph.acquisition import AcquiredContent
from worldgraph.contracts import EvidenceRecord, SourceRecord
from worldgraph.runtime import RuntimeContext


def _content(uri: str) -> AcquiredContent:
    text=("A weighing instrument must be calibrated before comparing sample mass.\n"
          "1. Record the instrument zero.\n2. Measure the sample mass.\n"
          "3. Compare it with a calibrated reference.")
    return AcquiredContent(url=uri,text=text,media_type="text/plain",content_hash=hashlib.sha256(text.encode()).hexdigest(),status=200,
                           metadata={"title":"Synthetic calibration fixture","fixture":True},
                           source_id="fixture-source-calibration",access_conditions={"fixture":True},provenance_status="synthetic_test_fixture")


def test_v05_query_reuses_fresh_source_knowledge_and_path_before_acquisition(tmp_path,monkeypatch):
    import worldgraph.capabilities as capabilities
    uri="https://example.test/calibration.txt"; calls=[]
    monkeypatch.setattr(capabilities,"acquire",lambda *args,**kwargs:(calls.append(uri) or _content(uri)))
    engine=RuntimeEngine(tmp_path/"cumulative.sqlite3",allowed_hosts={"example.test"})
    try:
        first=engine.handle(WorldGraphRequest(query="weighing calibration method",mode="research",source_urls=[uri],context={"domain":"physics"}))
        assert first.status=="ok" and len(calls)==1
        second=engine.handle(WorldGraphRequest(query="weighing calibration method",mode="research",source_urls=[uri],context={"domain":"physics"}))
        assert second.status=="ok" and len(calls)==1
        assert second.journey["reuse_before_acquisition"] is True
        assert second.journey["new_acquisition_count"]==0
        assert second.journey["reused_source_ids"]==["fixture-source-calibration"]
        assert second.journey["reused_counts"]["knowledge"]>=1
        assert second.journey["reused_counts"]["method"]>=1
        assert second.journey["reused_counts"]["path"]>=1
        assert any("calibrat" in str(item).casefold() for item in second.records)
    finally:
        engine.close()


def test_v05_source_cache_ttl_zero_forces_fresh_read(tmp_path,monkeypatch):
    import worldgraph.capabilities as capabilities
    uri="https://example.test/calibration.txt"; calls=[]
    monkeypatch.setattr(capabilities,"acquire",lambda *args,**kwargs:(calls.append(uri) or _content(uri)))
    engine=RuntimeEngine(tmp_path/"ttl.sqlite3",allowed_hosts={"example.test"})
    try:
        request=lambda ttl:WorldGraphRequest(query="weighing calibration method",mode="research",source_urls=[uri],context={"domain":"physics","source_reuse_ttl_days":ttl})
        engine.handle(request(7)); result=engine.handle(request(0))
        assert len(calls)==2
        assert result.journey["new_acquisition_count"]==1
        assert not result.journey["reused_source_ids"]
    finally:
        engine.close()


def test_v05_method_transfer_requires_explicit_conditions_and_cross_domain_evidence(tmp_path):
    engine=RuntimeEngine(tmp_path/"method-transfer.sqlite3")
    try:
        context=RuntimeContext(engine.store,"test")
        method={"id":"m-1","domain":"physics","preconditions":["instrument calibrated"],"assumptions":["measurement uncertainty known"]}
        source=SourceRecord(id="method-source",uri="https://example.test/method",allowed=True,status="retrieved",provider="fixture")
        engine.store.put_node(source,"source")
        evidence=EvidenceRecord(id="evidence-transfer-1",claim_id="m-1",source_id=source.id,stance="supports",context={"method_id":"m-1","target_domain":"biology","transfer_compatibility":True})
        engine.store.put_node(evidence,"evidence")
        incomplete=engine.registry.invoke("methods.evaluate_transfer",context,{"method":method,"target_context":{"domain":"biology"}})
        assert incomplete["status"]=="insufficient_conditions"
        assert incomplete["execution_authorized"] is False
        valid=engine.registry.invoke("methods.evaluate_transfer",context,{"method":method,"target_context":{"domain":"biology","established_conditions":["instrument calibrated"],"validated_assumptions":["measurement uncertainty known"],"domain_transfer_evidence":["evidence-transfer-1"]}})
        assert valid["status"]=="conditional_transfer_candidate"
        assert valid["execution_authorized"] is False
        refused=engine.registry.invoke("methods.evaluate_transfer",context,{"method":method,"target_context":{"domain":"biology","established_conditions":["instrument calibrated"],"validated_assumptions":["measurement uncertainty known"],"contradicted_conditions":["instrument calibrated"],"domain_transfer_evidence":["evidence-transfer-1"]}})
        assert refused["status"]=="incompatible_candidate"
    finally:
        engine.close()
