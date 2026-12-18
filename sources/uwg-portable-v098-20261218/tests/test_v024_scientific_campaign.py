from __future__ import annotations

from worldgraph import RuntimeEngine
from worldgraph.contracts import WorldGraphRequest


def test_scientific_campaign_requires_explicit_source_policy_and_persists_queue():
    engine = RuntimeEngine(":memory:", allowed_hosts={"science.example.org"})
    try:
        engine.source_registry.register("science.example.org", license="CC BY 4.0",
            terms_url="https://science.example.org/license", attribution="Example authors", source_role="primary")
        invalid = [{"url":"https://science.example.org/article", "domain":"physics",
                    "acquisition_compatible":True, "license_status":"identified", "ai_ingestion_restriction":True}]
        try:
            engine.public_api.scientific_campaign("create", campaign_id="bad-policy", items=invalid)
        except ValueError as exc:
            assert "AI-ingestion restriction" in str(exc)
        else:
            raise AssertionError("host must be registered with a full source policy")
        item = {**invalid[0], "ai_ingestion_restriction":False, "source_policy":{"license":"CC BY 4.0", "terms_url":"https://science.example.org/license",
                 "attribution":"Example authors", "source_role":"primary"}}
        result = engine.public_api.scientific_campaign("create", campaign_id="campaign-policy", items=[item])
        assert result["status"] == "QUEUED"
        state = engine.public_api.scientific_campaign("status", campaign_id="campaign-policy")
        assert state["status_counts"] == {"QUEUED": 1}
    finally:
        engine.close()


def test_staged_source_is_comprehended_by_canonical_runtime_without_raw_body_persistence(tmp_path):
    source_file = tmp_path / "sample.txt"
    source_text = ("Viscosity describes a fluid's resistance to flow. "
                   "Dynamic viscosity relates shear stress to velocity gradient under the stated conditions.\n")
    source_file.write_text(source_text, encoding="utf-8")
    engine = RuntimeEngine(":memory:", allowed_hosts={"science.example.org"}, allowed_file_roots={str(tmp_path)})
    try:
        response = engine.public_api.submit(WorldGraphRequest(
            query="Comprehend a short scientific source",
            mode="research",
            source_files=[str(source_file)],
            context={"domain":"physics", "source_uri_overrides":{str(source_file):"https://science.example.org/viscosity"},
                     "source_policy":{"license":"CC BY 4.0", "terms_url":"https://science.example.org/license",
                                      "attribution":"Example authors", "provider":"Example Institute", "source_role":"primary"},
                     "confront_sources":False, "comprehension_max_characters":10000},
        ))
        assert response.status in {"ok", "partial"}
        source = next(item for item in response.records if item.get("uri")=="https://science.example.org/viscosity")
        assert source["metadata"]["source_policy"]["license"] == "CC BY 4.0"
        assert source["content_hash"]
        serialized = str(engine.store.get_node(source["id"]))
        assert source_text not in serialized
        assert any(item.get("id") and item.get("provenance_ids") for item in response.records)
    finally:
        engine.close()


def test_campaign_reclaims_interrupted_acquiring_job_on_resume(tmp_path):
    source_file=tmp_path/"article.txt"
    source_file.write_text("Viscosity is a measure of resistance to flow. Dynamic viscosity relates shear stress to velocity gradient.",encoding="utf-8")
    engine = RuntimeEngine(":memory:", allowed_hosts={"science.example.org"}, allowed_file_roots={str(tmp_path)})
    try:
        engine.source_registry.register("science.example.org", license="CC BY 4.0",
            terms_url="https://science.example.org/license", attribution="Example authors", source_role="primary")
        item = {"url":"https://science.example.org/article", "domain":"biology", "title":"Article",
                "acquisition_compatible":True,"license_status":"identified",
                "source_policy":{"license":"CC BY 4.0","terms_url":"https://science.example.org/license",
                                 "attribution":"Example authors","source_role":"primary"}}
        created=engine.public_api.scientific_campaign("create",campaign_id="resume-test",items=[item])
        job_id=created["job_ids"][0]
        engine.public_api.scientific_campaign("attach_local_file",job_id=job_id,path=str(source_file))
        job=engine.store.get_node(job_id); job["status"]="ACQUIRING"; engine.store.put_node(job,"scientific_acquisition_job")
        engine.public_api.scientific_campaign("resume",campaign_id="resume-test")
        assert engine.store.get_node(job_id)["status"] == "COMPLETED_IN_SCOPE"
    finally:
        engine.close()


def test_patrimony_metrics_do_not_count_operational_traces_as_conceptual_knowledge():
    engine=RuntimeEngine(":memory:")
    try:
        engine.store.put_node({"id":"concept-one","label":"viscosity"},"concept")
        engine.store.put_node({"id":"step-one","operation":"parse"},"cognitive_method_step_execution")
        result=engine.public_api.patrimony("metrics")
        assert result["categories"]["conceptual"]["node_count"] >= 1
        assert result["categories"]["operational"]["node_count"] >= 1
        assert result["categories"]["conceptual"]["kinds"].get("cognitive_method_step_execution",0)==0
    finally:
        engine.close()
