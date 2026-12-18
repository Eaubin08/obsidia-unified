"""Tests d'intégration opérationnelle Obsidia (Monde étendu, preuve documentaire, JarJar et Studio E11)."""
from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from brody.api_server import app
from brody.monde.world_bridge import MondeWorldBridge
from brody.reasoning.documentary_proof_adapter import (
    compute_file_sha256,
    verify_documentary_claim,
)


def test_documentary_proof_adapter(tmp_path: Path) -> None:
    doc = tmp_path / "proof.md"
    doc.write_text("Obsidia fonctionne sous gouvernance KX108_ONLY.", encoding="utf-8")
    sha = compute_file_sha256(doc)

    ok = verify_documentary_claim(
        "KX108_ONLY",
        doc,
        allowed_roots=[tmp_path],
        expected_sha256=sha,
    )
    assert ok.verified is True
    assert ok.status == "DOCUMENT_CORROBORATED"

    bad_sha = verify_documentary_claim(
        "KX108_ONLY",
        doc,
        allowed_roots=[tmp_path],
        expected_sha256="0" * 64,
    )
    assert bad_sha.verified is False
    assert bad_sha.status == "DOCUMENT_HASH_MISMATCH"


def test_monde_unbounded_discovery_and_cost_tier() -> None:
    bridge = MondeWorldBridge()
    caps = bridge.discover_capabilities()
    assert caps["records_count"] > 20
    sel = bridge.select_engine_for_request("Combien font 12 * 8 ?", discovered_registry=caps)
    assert sel["cost_tier"] == "ZERO_CPU"
    assert sel["execution_authority"] == "NONE"
    assert sel["monde_capability_state"] == "OBSERVED_SOURCE"


def test_api_jarjar_fields_and_studio_e11_compose() -> None:
    client = TestClient(app)
    chat = client.post(
        "/api/brody/chat",
        json={"message": "Combien font 9 multiplié par 7 ?", "session_id": "jarjar_compat"},
    )
    assert chat.status_code == 200
    body = chat.json()
    assert "63" in body["response"]
    assert body["final_answer"] == body["answer_text"]
    assert body["readonly"] is True
    assert body["emits_act"] is False
    assert body["decision_authority"] == "KX108_ONLY"

    studio = client.post(
        "/api/studio/e11/compose",
        json={"idea": "Gouvernance KX108 dans Obsidia", "network": "LinkedIn"},
    )
    assert studio.status_code == 200
    sbody = studio.json()
    assert sbody["schema"] == "OBSIDIA_STUDIO_E11_CONSUMPTION_V1"
    assert sbody["human_approval_required"] is True
    assert sbody["publication_permitted"] is False
    assert sbody["decision_authority"] == "KX108_ONLY"
