"""V0.13 structured interpretation tests; fixtures are synthetic and offline."""
import json

from worldgraph.contracts import AssertionRecord, EvidenceRecord, SourceRecord, WorldGraphRequest
from worldgraph.runtime import RuntimeEngine
from worldgraph.source_interpreters import interpret_provider_payload


def _source(provider, suffix, **updates):
    values = dict(id=f"source-{suffix}", uri=f"https://example.test/{suffix}", media_type="application/json", title=suffix,
                  content_hash=f"sha256-{suffix}", allowed=True, status="retrieved", domain="science", provider=provider)
    values.update(updates)
    return SourceRecord(**values)


def test_ncbi_transport_fields_are_not_domain_records():
    source = _source("NCBI E-utilities", "ncbi")
    result = interpret_provider_payload("NCBI E-utilities", {
        "header": {"type": "esearch", "version": "0.3"},
        "esearchresult": {"count": "1", "retmax": "1", "idlist": {"id": "9606"}, "phrasesnotfound": ["madeup"]},
    }, source.model_dump(), "biology")
    records = result["records"]
    assert len(records) == 1
    assert records[0]["kind"] == "knowledge"
    assert records[0]["record"].context["identifier"] == "9606"
    assert "$.esearchresult.phrasesnotfound" in result["result"].technical_field_paths
    assert all("header" not in str(item["record"].model_dump()).lower() for item in records)


def test_gbif_match_is_taxon_not_occurrence_or_ecological_assertion():
    result = interpret_provider_payload("GBIF", {"usageKey": 123, "scientificName": "Lasius niger", "rank": "SPECIES", "status": "ACCEPTED", "confidence": 98, "matchType": "EXACT"}, _source("GBIF", "gbif").model_dump(), "biology")
    kinds = [item["kind"] for item in result["records"]]
    assert "entity" in kinds and "assertion" in kinds and "observation" in kinds
    assert not any("ecolog" in item["record"].model_dump().get("predicate", "").lower() for item in result["records"])
    observation = next(item["record"] for item in result["records"] if item["kind"] == "observation")
    assert observation.context["is_occurrence_observation"] is False


def test_gbif_v2_nested_usage_response_is_supported():
    result = interpret_provider_payload("GBIF", {"usage": {"key": 123, "name": "Lasius niger", "canonicalName": "Lasius niger", "rank": "SPECIES", "status": "ACCEPTED"}, "confidence": 98, "matchType": "EXACT"}, _source("GBIF", "gbif-v2").model_dump(), "biology")
    entity = next(item["record"] for item in result["records"] if item["kind"] == "entity")
    observation = next(item["record"] for item in result["records"] if item["kind"] == "observation")
    assert entity.label == "Lasius niger"
    assert observation.context["api_match_confidence"] == 98


def test_eonet_geometry_and_category_do_not_infer_cause():
    result = interpret_provider_payload("NASA EONET", {"events": [{"id": "E1", "title": "Storm", "categories": [{"id": "severeStorms", "title": "Severe Storms"}], "geometry": [{"date": "2026-01-01", "type": "Point", "coordinates": [1, 2]}]}]}, _source("NASA EONET", "eonet").model_dump(), "environment")
    assert not any("CAUSE" in item.predicate for item in result["edges"])
    obs = next(item["record"] for item in result["records"] if item["kind"] == "observation")
    assert obs.context["cause_inferred"] is False


def test_crossref_and_openalex_doi_share_canonical_publication_identity():
    cross = interpret_provider_payload("Crossref", {"message": {"items": [{"DOI": "https://doi.org/10.1000/AbC", "title": ["A paper"]}]}}, _source("Crossref", "crossref").model_dump(), "science")
    oa = interpret_provider_payload("OpenAlex", {"results": [{"id": "https://openalex.org/W1", "doi": "https://doi.org/10.1000/abc", "title": "A paper"}]}, _source("OpenAlex", "openalex").model_dump(), "science")
    left = next(item["record"] for item in cross["records"] if item["kind"] == "entity")
    right = next(item["record"] for item in oa["records"] if item["kind"] == "entity")
    assert left.id == right.id
    assert cross["origins"][0].id == oa["origins"][0].id


def test_wikidata_claims_keep_qualifiers_rank_and_reference_context():
    payload = {"entities": {"Q42": {"labels": {"en": {"value": "Douglas Adams"}}, "descriptions": {"en": {"value": "English writer"}}, "claims": {"P569": [{"rank": "normal", "mainsnak": {"datavalue": {"value": {"time": "+1952-03-11T00:00:00Z", "precision": 11}}}, "qualifiers": {"P1480": [{"datavalue": {"value": "circa"}}]}, "references": [{"snaks": {"P248": [{"datavalue": {"value": "Q123"}}]}}]}]}}}}
    result = interpret_provider_payload("Wikidata", payload, _source("Wikidata", "wd-claims").model_dump(), "history")
    assertion = next(item["record"] for item in result["records"] if item["kind"] == "assertion")
    evidence = next(item["record"] for item in result["records"] if item["kind"] == "evidence")
    assert assertion.predicate == "P569"
    assert assertion.context["qualifiers"]["P1480"] == ["circa"]
    assert assertion.context["reference_count"] == 1
    assert evidence.context["reference_keys"]
    assert assertion.epistemic_status == "asserted_in_source"


def test_unknown_json_schema_stays_uninterpreted():
    result = interpret_provider_payload("Unknown Provider", {"header": {"token": "field"}, "data": ["marine biology"]}, _source("Unknown Provider", "unknown").model_dump(), "biology")
    assert result["result"].status == "uninterpreted"
    assert result["records"] == [] and result["semantic_text"] == []


def test_jsonld_is_interpreted_as_unresolved_candidates_without_context_fetch():
    result = interpret_provider_payload("Generic", {"@context": "https://context.example/vocab", "@graph": [{"@id": "urn:sample:1", "@type": "urn:Thing", "name": "Sample", "urn:mass": {"@value": 4, "@type": "urn:kg"}, "urn:related": {"@id": "urn:sample:2"}}]}, _source("Generic", "jsonld").model_dump(), "science")
    assert result["result"].schema_id == "jsonld.graph.v1"
    assert result["result"].status == "interpreted"
    assert any(item["kind"] == "assertion" for item in result["records"])
    assert all(item["record"].context.get("remote_context_resolved") is False for item in result["records"] if item["kind"] in {"entity", "assertion"})
    assert any(item.predicate.startswith("JSONLD:") and item.context["relation_semantics_unresolved"] for item in result["edges"])


def test_interpreter_and_epistemic_capabilities_are_registered(tmp_path):
    engine = RuntimeEngine(tmp_path / "runtime.sqlite3")
    try:
        names = {item["name"] for item in engine.registry.descriptors()}
        assert {"acquisition.interpret", "epistemic.assess_independence", "epistemic.corroborate", "anti_ouroboros.semantic_repetition", "knowledge.answer_grounded"} <= names
        planned = engine.public_api.dynamic_exploration("discover", "water phase pressure temperature", domain="physics").journey["dynamic_exploration"]
        dimension_names = {item["name"] for item in planned["dimensions"]}
        assert {"Objectif", "Vérification", "Échelle", "Lois et structures"} <= dimension_names
    finally:
        engine.close()


def test_same_doi_from_two_providers_is_shared_origin_not_independent(tmp_path):
    engine = RuntimeEngine(tmp_path / "origins.sqlite3")
    try:
        sources = [_source("OpenAlex", "oa"), _source("Crossref", "cr")]
        for source in sources:
            engine.store.put_node(source, "source")
        for source, provider, payload in (
            (sources[0], "OpenAlex", {"results": [{"id": "W1", "doi": "10.1000/shared", "title": "Same work"}]}),
            (sources[1], "Crossref", {"message": {"items": [{"DOI": "10.1000/shared", "title": ["Same work"]}]}}),
        ):
            engine.registry.invoke("acquisition.interpret", engine.public_api._context("interpret"), {"source_id": source.id, "provider": provider, "structured_payload": payload})
        assessment = engine.public_api.assess_independence(source_ids=[x.id for x in sources])
        assert assessment["assessment"]["overall_status"] == "common_origin_identified"
        assert assessment["independent_corroboration_established"] is False
        assert len(assessment["common_origins"]) == 1
    finally:
        engine.close()


def test_grounded_answer_abstains_without_assertions_and_cites_persisted_evidence(tmp_path):
    engine = RuntimeEngine(tmp_path / "grounded.sqlite3")
    try:
        empty = engine.public_api.grounded_answer("What is the answer?")
        assert empty.status == "partial"
        assert "abstaining" in empty.answer

        source = _source("fixture", "grounded")
        engine.store.put_node(source, "source")
        claim = AssertionRecord(subject="water", predicate="has_taxonomic_rank", object_value="not applicable", domain="synthetic", provenance_ids=[source.id], epistemic_status="asserted_in_source")
        proof = EvidenceRecord(claim_id=claim.id, source_id=source.id, excerpt="Synthetic test fixture statement", stance="asserted_in_source", subject=claim.subject, predicate=claim.predicate, object_value=claim.object_value)
        claim.evidence_ids = [proof.id]
        engine.store.put_node(claim, "assertion"); engine.store.put_node(proof, "evidence")
        answer = engine.public_api.grounded_answer("What is recorded?", record_ids=[claim.id])
        assert answer.status == "ok"
        assert answer.journey["answer"]["claims"][0]["evidence_ids"] == [proof.id]
        assert answer.journey["answer"]["claims"][0]["source_ids"] == [source.id]
        assert "not automatically true" in answer.limitations[0]
    finally:
        engine.close()


def test_canonical_grounded_answer_mode_and_repetition_capability(tmp_path):
    engine = RuntimeEngine(tmp_path / "canonical.sqlite3")
    try:
        response = engine.handle(WorldGraphRequest(query="unprepared subject", mode="grounded_answer"))
        assert response.status == "partial"
        assert response.journey["runtime"] == "central"
        report = engine.public_api.epistemic_action("semantic-repetition", limit=10)
        assert report["similarity_used"] is False
        assert report["truth_effect"] is False
    finally:
        engine.close()


def test_legacy_flattened_graph_audit_is_non_destructive(tmp_path):
    engine = RuntimeEngine(tmp_path / "legacy.sqlite3")
    try:
        source = _source("legacy", "flattened", metadata={"extractor": "json-path-flatten", "leaf_count": 14})
        engine.store.put_node(source, "source")
        before = engine.store.db.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        audit = engine.public_api.epistemic_action("audit-legacy", limit=10)
        after = engine.store.db.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        assert audit["legacy_flattened_sources"] == 1
        assert audit["items"][0]["reinterpretation_status"] == "blocked_raw_payload_unavailable"
        assert audit["destructive_changes"] == 0
        assert after == before + 1
    finally:
        engine.close()
