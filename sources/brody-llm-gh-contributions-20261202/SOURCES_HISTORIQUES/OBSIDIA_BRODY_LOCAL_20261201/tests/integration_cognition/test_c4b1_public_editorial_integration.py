"""C4-B1 public native-editorial execution; all transports stay in memory."""
from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path

import pytest
from fastapi import Header, HTTPException
from fastapi.testclient import TestClient

from apps.obsidia_api import brody_editorial_composition as producer
from apps.obsidia_api import main as brody_main
from apps.obsidia_api.auth import require_api_key
from apps.obsidia_api.brody_real_response_pipeline import run_brody_real_response_pipeline
from apps.obsidia_api.routes import brody as brody_route
from tests.integration_cognition.native_editorial_capacity_support import BRIEF as C4_UNRESOLVED_BRIEF
from tests.integration_cognition.test_brody_editorial_generalization import BRIEFS


REPO_ROOT = Path(__file__).resolve().parents[2]
STUDIO_ROOT = Path(
    r"C:\Users\Aubin\Desktop\OBSIDIA_WORLDS\_codex_isolated\obsidia-studio-recovery-v1"
)
TEST_API_KEY = "c4b1-isolated-test-key-only"
ADMISSIBLE_BRIEF = BRIEFS["A"]


@pytest.fixture
def isolated_public_route(monkeypatch):
    monkeypatch.setenv("OBSIDIA_ROUTER_ROOT", str(REPO_ROOT))
    monkeypatch.setenv("OBSIDIA_STUDIO_API_KEY", TEST_API_KEY)
    monkeypatch.setenv("OBSIDIA_API_KEY", TEST_API_KEY)
    monkeypatch.setenv("OBSIDIA_AUTH_ENABLED", "true")

    async def test_auth(x_api_key: str | None = Header(default=None, alias="X-API-Key")):
        if x_api_key != TEST_API_KEY:
            raise HTTPException(status_code=401, detail="TEST_AUTH_REFUSED")

    monkeypatch.setitem(brody_main.app.dependency_overrides, require_api_key, test_auth)
    assert Path(producer.__file__).resolve().is_relative_to(REPO_ROOT)
    assert Path(brody_route.__file__).resolve().is_relative_to(REPO_ROOT)
    return brody_main.app


@pytest.mark.parametrize("version", ["V1", "V2"])
def test_public_route_emits_real_native_artifact_and_studio_holds_missing_checkpoint(
    version, isolated_public_route, monkeypatch
):
    direct = producer.compose_native_editorial(ADMISSIBLE_BRIEF, version=version)
    assert direct["status"] == "DRAFT_AVAILABLE", direct["hold_reasons"]
    assert producer.validate_native_editorial_artifact(direct, brief=ADMISSIBLE_BRIEF)
    pipeline = run_brody_real_response_pipeline(ADMISSIBLE_BRIEF, editorial_version=version)
    assert pipeline["source"] == f"BRODY_NATIVE_EDITORIAL_{version}"
    assert pipeline["editorial_route_status"] == "NATIVE_CANDIDATE_VALIDATED"
    dependency_map = pipeline["editorial_dependency_mapping"]
    assert dependency_map["can_expose_nondependent_draft"] is True
    assert {row["status"] for row in dependency_map["targets"]} == {
        "REQUEST_FRAMING_UNUSED",
        "PLATFORM_FRAMING_UNUSED",
    }

    monkeypatch.syspath_prepend(str(STUDIO_ROOT))
    studio_ai = importlib.import_module("studio_ai")
    studio_deployment = importlib.import_module("studio_e11_deployment")
    studio_native = importlib.import_module("studio_native_editorial")
    assert Path(studio_ai.__file__).resolve().is_relative_to(STUDIO_ROOT)
    assert Path(studio_deployment.__file__).resolve().is_relative_to(STUDIO_ROOT)
    assert Path(studio_native.__file__).resolve().is_relative_to(STUDIO_ROOT)
    assert not (studio_deployment.DEPLOYMENT / "producer_cbad0125" / "source").exists()
    assert studio_deployment.verify_checkpoint(studio_deployment.BASE_URL) is None

    observed = {}

    class MemoryResponse:
        def __init__(self, body):
            self.body = body

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def read(self, *_args):
            return self.body

    class MemoryOpener:
        def open(self, request, timeout):
            observed["request"] = json.loads(request.data.decode("utf-8"))
            with TestClient(isolated_public_route) as client:
                response = client.post(
                    "/api/brody/chat",
                    json=observed["request"],
                    headers=dict(request.header_items()),
                )
            observed["http_status"] = response.status_code
            observed["body"] = response.json()
            return MemoryResponse(response.content)

    monkeypatch.setattr(studio_ai.urllib.request, "build_opener", lambda *_handlers: MemoryOpener())
    with pytest.raises(studio_ai.InferenceError, match="BRODY_NATIVE_ARTIFACT_INVALID"):
        studio_ai.generate(ADMISSIBLE_BRIEF, use_ingress=False, editorial_version=version)

    body = observed["body"]
    artifact = body["editorial_artifact"]
    snapshot = body["editorial_composition_snapshot"]
    assert observed["http_status"] == 200
    assert observed["request"]["message"] == ADMISSIBLE_BRIEF
    assert observed["request"]["allow_provider"] is False
    assert observed["request"]["allow_local_model"] is False
    assert observed["request"]["allow_memory_candidate"] is False
    assert observed["request"]["allow_manual_apply"] is False
    assert body["editorial_route_status"] == "CONSULTATIVE_DRAFT_AVAILABLE"
    assert body["final_answer_source"] == f"BRODY_NATIVE_EDITORIAL_{version}"
    assert artifact["schema"] == f"BRODY_PUBLIC_EDITORIAL_ARTIFACT_{version}"
    assert snapshot["schema"] == direct["schema"] == f"BRODY_NATIVE_EDITORIAL_{version}"
    assert snapshot["status"] == direct["status"] == "DRAFT_AVAILABLE"
    assert artifact["draft"] == snapshot["draft"] == direct["draft"]
    assert artifact["draft"]["author"] == artifact["provenance"]["author"] == "BRODY"
    assert artifact["provenance"]["brief_sha256"] == producer.digest(ADMISSIBLE_BRIEF)
    assert artifact["provenance"]["model_calls"] == 0
    assert artifact["provenance"] == snapshot["provenance"]
    assert artifact["editorial_plan"] == snapshot["editorial_plan"]
    assert snapshot["realization"]["status"] == "REALIZED"
    if version == "V2":
        assert artifact["realization"] == snapshot["realization"]
        assert artifact["evidence_refs"] == snapshot["evidence_refs"] == []
    assert artifact["uncertainties"] == snapshot["uncertainties"]
    assert body["pre_reasoning_snapshot"] == snapshot["pre_reasoning"]
    assert body["pre_reasoning_snapshot"]["unknowns"] == ["redige", "linkedin"]
    assert body["final_answer"] == body["response"] == "<POST>" + artifact["draft"]["text"] + "</POST>"
    assert body["readonly"] is True and body["advisory_only"] is True
    assert body["decision_authority"] == "KX108_ONLY"
    assert body["memory_write"] is False
    assert artifact["memory_status"] == "MEMORY_WRITE_HOLD"
    assert body["emits_act"] is False and artifact["publication_permitted"] is False
    assert artifact["human_review_required"] is True
    assert producer.digest(artifact["draft"]["text"]) == artifact["draft"]["sha256"]
    if version == "V2":
        assert body["editorial_version_requested"] == "V2"
        assert artifact["editorial_version"] == "V2"
        assert artifact["selection_provenance"] == {
            "kind": "EXPLICIT_REQUEST_FIELD",
            "field": "editorial_version",
            "requested": "V2",
            "selected": "V2",
        }


@pytest.mark.parametrize("version", ["V1", "V2"])
def test_unresolved_source_place_keeps_public_editorial_on_hold(version, isolated_public_route):
    request = brody_route.BrodyChatRequest(
        message=C4_UNRESOLVED_BRIEF,
        language="fr",
        editorial_version=version,
        allow_local_model=False,
        allow_provider=False,
        allow_memory_candidate=False,
        allow_manual_apply=False,
    )
    from fastapi.testclient import TestClient

    with TestClient(isolated_public_route) as client:
        response = client.post("/api/brody/chat", json=request.model_dump(),
                               headers={"X-API-Key": TEST_API_KEY})
    body = response.json()
    pipeline = run_brody_real_response_pipeline(C4_UNRESOLVED_BRIEF, editorial_version=version)
    direct = producer.compose_native_editorial(
        C4_UNRESOLVED_BRIEF,
        pre_reasoning_snapshot=pipeline["pre_reasoning_snapshot"],
        version=version,
    )
    dependency_map = pipeline["editorial_dependency_mapping"]
    assert direct["status"] == "DRAFT_AVAILABLE"
    assert dependency_map["can_expose_nondependent_draft"] is False
    assert any(row["target"] == "ardennes" and row["status"] == "UNMAPPED_UNRESOLVED"
               for row in dependency_map["targets"])
    assert pipeline["source"] == "PRE_REASONING_UNRESOLVED_SYMBOL"
    assert pipeline["editorial_route_status"] == "HOLD"
    assert response.status_code == 200
    assert body["editorial_route_status"] == "HOLD"
    assert body["final_answer_source"] == "BRODY_EDITORIAL_HOLD"
    assert "editorial_artifact" not in body
    assert "ardennes" in body["pre_reasoning_snapshot"]["unknowns"]
    assert body["memory_write"] is False and body["decision_authority"] == "KX108_ONLY"


def test_essential_unknown_topic_is_not_published(isolated_public_route):
    unknown_brief = BRIEFS["A"].replace("l'IA", "le florvaxium")
    result = producer.compose_native_editorial(unknown_brief)
    assert result["status"] == "HOLD"
    assert result["draft"] is None
    request = brody_route.BrodyChatRequest(
        message=unknown_brief,
        language="fr",
        allow_local_model=False,
        allow_provider=False,
        allow_memory_candidate=False,
        allow_manual_apply=False,
    )
    with TestClient(isolated_public_route) as client:
        response = client.post("/api/brody/chat", json=request.model_dump(),
                               headers={"X-API-Key": TEST_API_KEY})
    body = response.json()
    assert response.status_code == 200
    assert body["editorial_route_status"] == "HOLD"
    assert "editorial_artifact" not in body
    assert body["final_answer_source"] == "BRODY_EDITORIAL_HOLD"


def test_ambiguous_subject_remains_held(isolated_public_route):
    ambiguous_brief = BRIEFS["A"].replace(
        "peut utiliser l'IA", "peut et ne peut pas utiliser l'IA"
    )
    direct = producer.compose_native_editorial(ambiguous_brief)
    assert direct["status"] == "HOLD"
    assert direct["draft"] is None
    request = brody_route.BrodyChatRequest(
        message=ambiguous_brief,
        language="fr",
        allow_local_model=False,
        allow_provider=False,
        allow_memory_candidate=False,
        allow_manual_apply=False,
    )
    with TestClient(isolated_public_route) as client:
        response = client.post("/api/brody/chat", json=request.model_dump(),
                               headers={"X-API-Key": TEST_API_KEY})
    body = response.json()
    assert response.status_code == 200
    assert body["editorial_route_status"] == "HOLD"
    assert body["final_answer_source"] == "BRODY_EDITORIAL_HOLD"
    assert "editorial_artifact" not in body
