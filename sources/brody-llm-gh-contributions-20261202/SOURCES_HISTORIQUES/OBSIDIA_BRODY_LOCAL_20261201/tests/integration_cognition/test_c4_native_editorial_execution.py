"""C4 checks for the real isolated native editorial producer.

This does not certify the public API/Studio connection. The public path has
separate fail-closed gates and is reported separately.
"""
from pathlib import Path
import json
import sys

import pytest
from fastapi import Header, HTTPException
from fastapi.testclient import TestClient

from tests.integration_cognition.native_editorial_capacity_support import BRIEF
from apps.obsidia_api import brody_editorial_composition as producer
from apps.obsidia_api import brody_real_response_pipeline, brody_true_voice_adapter
from apps.obsidia_api.auth import require_api_key
from apps.obsidia_api import main as brody_main
from apps.obsidia_api.routes import brody as brody_route

brody_app = brody_main.app


REPO_ROOT = Path(__file__).resolve().parents[2]
STUDIO_ROOT = Path(
    r"C:\Users\Aubin\Desktop\OBSIDIA_WORLDS\_codex_isolated\obsidia-studio-recovery-v1"
)


@pytest.mark.parametrize("version", ["V1", "V2"])
def test_c4_real_composer_emits_versioned_consultative_draft(version, monkeypatch):
    monkeypatch.setenv("OBSIDIA_ROUTER_ROOT", str(REPO_ROOT))
    assert Path(producer.__file__).resolve().is_relative_to(REPO_ROOT)
    assert Path(brody_real_response_pipeline.__file__).resolve().is_relative_to(REPO_ROOT)
    assert Path(brody_true_voice_adapter.__file__).resolve().is_relative_to(REPO_ROOT)
    assert Path(brody_main.__file__).resolve().is_relative_to(REPO_ROOT)
    assert Path(brody_route.__file__).resolve().is_relative_to(REPO_ROOT)

    artifact = producer.compose_native_editorial(BRIEF, version=version)

    assert artifact["status"] == "DRAFT_AVAILABLE", artifact["hold_reasons"]
    assert artifact["schema"] == f"BRODY_NATIVE_EDITORIAL_{version}"
    assert artifact["draft"]["author"] == "BRODY"
    assert artifact["draft"]["text"] != BRIEF
    assert artifact["draft"]["factual_claims"] == []
    assert artifact["provenance"]["author"] == "BRODY"
    assert artifact["provenance"]["model_calls"] == 0
    assert artifact["provenance"]["brief_sha256"]
    assert artifact["readonly"] is True
    assert artifact["decision_authority"] == "KX108_ONLY"
    assert artifact["memory_write"] is False
    assert artifact["memory_status"] == "MEMORY_WRITE_HOLD"
    assert artifact["evidence_refs"] == []
    assert producer.validate_native_editorial_artifact(artifact, brief=BRIEF)


@pytest.mark.parametrize("version", ["V1", "V2"])
def test_c4_public_studio_path_keeps_unresolved_request_held(version, monkeypatch):
    """Run real Studio and Brody route; this is a HOLD probe, not a feature PASS."""
    monkeypatch.setenv("OBSIDIA_ROUTER_ROOT", str(REPO_ROOT))
    monkeypatch.setenv("OBSIDIA_STUDIO_API_KEY", "c4-isolated-test-key-only")
    monkeypatch.setenv("OBSIDIA_API_KEY", "c4-isolated-test-key-only")
    monkeypatch.setenv("OBSIDIA_AUTH_ENABLED", "true")
    sys.path.insert(0, str(STUDIO_ROOT))
    import studio_ai
    import studio_e11_deployment

    assert Path(studio_ai.__file__).resolve().is_relative_to(STUDIO_ROOT)
    assert studio_e11_deployment.verify_checkpoint(studio_e11_deployment.BASE_URL) is None

    async def test_auth(x_api_key: str | None = Header(default=None, alias="X-API-Key")):
        if x_api_key != "c4-isolated-test-key-only":
            raise HTTPException(status_code=401, detail="TEST_AUTH_REFUSED")

    monkeypatch.setitem(brody_app.dependency_overrides, require_api_key, test_auth)
    seen = {}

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
            seen["request"] = json.loads(request.data.decode("utf-8"))
            with TestClient(brody_app) as client:
                response = client.post(
                    "/api/brody/chat",
                    json=seen["request"],
                    headers=dict(request.header_items()),
                )
            seen["status"] = response.status_code
            seen["body"] = response.json()
            return MemoryResponse(response.content)

    monkeypatch.setattr(
        studio_ai.urllib.request, "build_opener", lambda *_handlers: MemoryOpener()
    )
    with pytest.raises(studio_ai.InferenceError, match="BRODY_NATIVE_ARTIFACT_INVALID"):
        studio_ai.generate(BRIEF, use_ingress=False, editorial_version=version)

    body = seen["body"]
    assert seen["status"] == 200
    assert body["editorial_route_status"] == "HOLD"
    assert body["final_answer_source"] == "BRODY_EDITORIAL_HOLD"
    expected_refusals = ["EDITORIAL_PIPELINE_REFUSAL"]
    if version == "V2":
        expected_refusals.append("EDITORIAL_V2_OPT_IN_NOT_BOUND")
    assert body["editorial_refusal_reasons"] == expected_refusals
    assert "editorial_artifact" not in body
    assert seen["request"]["message"] == BRIEF
    if version == "V1":
        assert "editorial_version" not in seen["request"]
    else:
        assert seen["request"]["editorial_version"] == "V2"
