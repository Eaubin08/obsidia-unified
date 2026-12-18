import json
import os
from pathlib import Path

from fastapi.testclient import TestClient

from apps.obsidia_api.main import app
from apps.obsidia_api.p1p6_advisory import build_linguistic_advisory
from periphery.language.lexical_corpus import corpus_identity


client = TestClient(app)


def test_advisory_is_disabled_by_default(monkeypatch):
    monkeypatch.delenv("BRODY_P1P6_ADVISORY_ENABLED", raising=False)
    assert build_linguistic_advisory("Bonjour.", "fr") is None


def test_missing_resource_returns_explicit_unresolved(monkeypatch):
    monkeypatch.setenv("BRODY_P1P6_ADVISORY_ENABLED", "1")
    monkeypatch.delenv("BRODY_FREEDICT_TEI_PATH", raising=False)
    result = build_linguistic_advisory("Bonjour.", "fr")
    assert result["status"] == "UNRESOLVED"
    assert result["reason"] == "RESOURCE_PATH_UNCONFIGURED"


def test_invalid_resource_sha_returns_explicit_unresolved(monkeypatch, tmp_path):
    real_path = Path(os.environ["BRODY_TEST_FREEDICT_PATH"])
    altered = bytearray(real_path.read_bytes())
    altered[-1] = ord(" ") if altered[-1] != ord(" ") else ord("\n")
    bad_path = tmp_path / "freedict_bad_hash.tei"
    bad_path.write_bytes(altered)
    monkeypatch.setenv("BRODY_P1P6_ADVISORY_ENABLED", "1")
    monkeypatch.setenv("BRODY_FREEDICT_TEI_PATH", str(bad_path))
    result = build_linguistic_advisory("Bonjour.", "fr")
    assert result["status"] == "UNRESOLVED"
    assert result["reason"] == "RESOURCE_SHA256_MISMATCH"


def test_real_freedict_produces_sourced_candidates_and_uncertainties(monkeypatch):
    monkeypatch.setenv("BRODY_P1P6_ADVISORY_ENABLED", "1")
    monkeypatch.setenv("BRODY_FREEDICT_TEI_PATH", os.environ["BRODY_TEST_FREEDICT_PATH"])
    result = build_linguistic_advisory("Bonjour, Marie.", "fr")
    assert result["schema_version"] == "BRODY_P1P6_ADVISORY_V0"
    assert result["source"]["source_version"] == "0.4.1"
    assert result["source"]["source_sha256"] == "de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114"
    assert result["summary"]["lexical_candidate_count"] > 0
    tokens = result["lexical_grounding"]["tokens"]
    assert all("lexical_candidates" in token for token in tokens)
    assert any(candidate.get("source_form", {}).get("entry_ref") for token in tokens for candidate in token["lexical_candidates"])
    identity = corpus_identity()
    if identity.get("status") == "READY":
        assert result["status"] in {"CANDIDATE", "AMBIGUOUS"}
        assert result["summary"]["p1_corpus"]["status"] == "READY"
        assert result["summary"]["p1_corpus"]["database_sha256"] == identity["database_sha256"]
        assert "P1_LEXICAL_CORPUS_UNAVAILABLE" not in result["uncertainties"]
    else:
        assert result["status"] == "HOLD"
        assert result["reason"] == "P1_LEXICAL_CORPUS_UNAVAILABLE"
        assert result["summary"]["p1_corpus"]["status"] == "HOLD"
        assert "P1_LEXICAL_CORPUS_UNAVAILABLE" in result["uncertainties"]
    assert "text" not in result


def test_openapi_documents_optional_advisory_without_response_filtering():
    openapi = app.openapi()
    schema = openapi["paths"]["/api/brody/chat"]["post"]["responses"]["200"]["content"]["application/json"]["schema"]
    component_name = schema["$ref"].rsplit("/", 1)[-1]
    component = openapi["components"]["schemas"][component_name]
    assert component_name == "BrodyChatResponseWithLinguisticAdvisory"
    assert component["additionalProperties"] is True
    assert "linguistic_advisory" in component["properties"]


def test_http_advisory_does_not_change_answer_or_governance(monkeypatch):
    message = "La lune éclaire le jardin."
    request = {"message": message, "language": "fr", "allow_provider": False}
    monkeypatch.delenv("BRODY_P1P6_ADVISORY_ENABLED", raising=False)
    before = client.post("/api/brody/chat", json=request)
    assert before.status_code == 200
    before_data = before.json()

    monkeypatch.setenv("BRODY_P1P6_ADVISORY_ENABLED", "1")
    monkeypatch.setenv("BRODY_FREEDICT_TEI_PATH", os.environ["BRODY_TEST_FREEDICT_PATH"])
    after = client.post("/api/brody/chat", json=request)
    assert after.status_code == 200
    after_data = after.json()

    assert "linguistic_advisory" not in before_data
    assert isinstance(after_data.get("linguistic_advisory"), dict)
    for key in ("response", "final_answer", "decision_authority", "readonly", "memory_write", "emits_act", "kernel_mutation", "provider_called", "selected_provider"):
        assert before_data.get(key) == after_data.get(key), key
    assert after_data["decision_authority"] == "KX108_ONLY"
    assert after_data["readonly"] is True
    assert after_data["memory_write"] is False
    assert after_data["emits_act"] is False


def test_english_route_gets_only_explicit_unsupported_advisory(monkeypatch):
    monkeypatch.setenv("BRODY_P1P6_ADVISORY_ENABLED", "1")
    response = client.post("/api/brody/chat", json={"message": "The garden is quiet.", "language": "en", "allow_provider": False})
    assert response.status_code == 200
    packet = response.json()
    assert packet["linguistic_advisory"]["status"] == "UNRESOLVED"
    assert packet["linguistic_advisory"]["reason"] == "UNSUPPORTED_LANGUAGE"
