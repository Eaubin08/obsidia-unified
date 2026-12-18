"""V0.14 tests: source-grounded summaries in the shared graph."""
from worldgraph.contracts import SourceRecord, WorldGraphRequest
from worldgraph.runtime import RuntimeEngine


def _source(engine, suffix, domain="science"):
    source=SourceRecord(id=f"source-{suffix}",uri=f"https://example.test/{suffix}",media_type="text/markdown",title=f"Document {suffix}",content_hash=f"source-hash-{suffix}",allowed=True,status="retrieved",domain=domain)
    engine.store.put_node(source,"source")
    return source


def test_comprehension_persists_extracts_and_summary_in_shared_graph(tmp_path):
    engine=RuntimeEngine(tmp_path/"comprehension.sqlite3")
    try:
        source=_source(engine,"open-text")
        text="""# Fluid mechanics

## Definition
A fluid is defined as a material that deforms continuously under applied shear stress. Pressure is force per unit area.

## Method
1. Measure the fluid density under controlled conditions.
2. Record pressure and temperature with calibrated instruments.

The conservation equation is rho = m / V. Viscosity depends on temperature in many liquids.
"""
        result=engine.public_api.comprehend_source(source.id,text,title=source.title,domain="physics")
        assert result["status"]=="summarized"
        assert result["coverage"]["retained_raw_content"] is False
        assert result["definitions"] and result["methods"] and result["equations"]
        assert engine.store.node_kind(result["summary_id"])=="knowledge_summary"
        assert engine.store.get_node(result["summary_id"])["context"]["not_deep_understanding"] is True
        assert engine.store.node_kind(result["native_enrichment_ids"][0])=="MemoryRepresentation"
        assert engine.store.node_kind(result["native_enrichment_ids"][1])=="FractalStructure"
        assert engine.store.node_kind(result["continuum_context_id"])=="ContinuumContext"
        assert engine.store.list_nodes("evidence",10)
        assert any(edge["predicate"]=="SOURCE_FOR" for edge in engine.store.traverse(source.id,1))
        recovered=engine.public_api.retrieve_summaries("fluid mechanics")
        assert recovered["items"] and recovered["items"][0]["summary"]["id"]==result["summary_id"]
    finally:
        engine.close()


def test_cumulative_summary_preserves_versions_and_deduplicates_claims(tmp_path):
    engine=RuntimeEngine(tmp_path/"summary-evolution.sqlite3")
    try:
        one=_source(engine,"one"); two=_source(engine,"two")
        a=engine.public_api.comprehend_source(one.id,"# Fluid\nA fluid is defined as a material that flows.",domain="physics")
        b=engine.public_api.comprehend_source(two.id,"# Fluids\nA fluid is defined as a material that flows. Pressure acts on surfaces.",domain="physics")
        result=engine.public_api.enrich_summaries([a["summary_id"],b["summary_id"]])
        assert result["prior_versions_preserved"] is True
        assert result["independence_established"] is False
        assert engine.store.node_kind(a["summary_id"])=="knowledge_summary"
        assert engine.store.node_kind(b["summary_id"])=="knowledge_summary"
        assert engine.store.node_kind(result["summary"]["id"])=="knowledge_summary"
        assert all(len(claim["occurrences"])>=1 for claim in result["claims"])
    finally:
        engine.close()


def test_canonical_understand_acquisition_persists_uwg_summary(tmp_path):
    root=tmp_path/"allowed"; root.mkdir()
    document=root/"lesson.md"
    document.write_text("""# Phase change
## Definition
Temperature is a measure of thermal state.
Water boils at 100 °C at standard atmospheric pressure.
""",encoding="utf-8")
    engine=RuntimeEngine(tmp_path/"runtime.sqlite3",allowed_file_roots={str(root)})
    try:
        response=engine.handle(WorldGraphRequest(query="Understand phase changes",mode="understand",source_files=[str(document)],context={"domain":"physics"}))
        assert response.status=="ok"
        summaries=engine.store.list_nodes("knowledge_summary",10)
        lexical=next((item for item in summaries if item.get("context",{}).get("summary_type")=="UWG_extractive"),None)
        semantic=next((item for item in summaries if item.get("context",{}).get("summary_type")=="UWG_semantic_composition"),None)
        assert lexical and lexical["context"]["summary_type"]=="UWG_extractive"
        assert semantic and semantic["context"]["proposition_ids"]
        assert lexical["provenance_ids"] and semantic["provenance_ids"]
        assert any(item.get("kind")=="knowledge_summary" for item in response.graph_changes)
    finally:
        engine.close()


def test_nonexistent_source_is_rejected_and_empty_text_not_promoted(tmp_path):
    engine=RuntimeEngine(tmp_path/"invalid.sqlite3")
    try:
        try:
            engine.public_api.comprehend_source("missing-source","some text")
        except ValueError as exc:
            assert "existing source" in str(exc)
        else:
            raise AssertionError("missing source should be rejected")
        source=_source(engine,"empty")
        result=engine.public_api.comprehend_source(source.id,"  ")
        assert result["status"]=="partial" and not result["summary_ids"]
        assert not engine.store.list_nodes("knowledge_summary",10)
    finally:
        engine.close()


def test_understand_reuses_persisted_summary_before_any_acquisition(tmp_path):
    database=tmp_path/"reused.sqlite3"
    first=RuntimeEngine(database)
    source=_source(first,"reusable")
    result=first.public_api.comprehend_source(source.id,"# Fluid\nFluid flow depends on pressure and viscosity.",domain="physics")
    summary_id=result["summary_id"]
    first.close()
    restarted=RuntimeEngine(database)
    try:
        response=restarted.handle(WorldGraphRequest(query="fluid flow pressure viscosity",mode="understand",context={"domain":"physics"}))
        assert response.journey["summary_records_retrieved"]>=1
        assert summary_id in response.journey["reused_record_ids"]
        assert any(item.get("id")==summary_id for item in response.records)
        assert response.journey["new_acquisition_count"]==0
    finally:
        restarted.close()
