"""F4: the real Brody cognition adapter consumes the selected grammar language."""
from __future__ import annotations

import ast
import hashlib
from pathlib import Path

import pytest

from app.integration.cognition_shadow_memory_v0 import run_cognition_shadow_with_memory


ROOT = Path(__file__).resolve().parents[2]
ROUTE_SOURCE = ROOT / "apps" / "obsidia_api" / "routes" / "brody.py"


def _snapshot(query: str) -> dict:
    return {
        "schema_version": "OBSIDIA_NATIVE_MEMORY_RETRIEVAL_V1",
        "status": "MEMORY_NOT_REQUIRED",
        "query": query,
        "selected_items": [],
        "selected_items_count": 0,
        "readonly": True,
        "memory_authority": False,
        "memory_write": False,
        "canonical_write": False,
        "auto_promotion": False,
        "kernel_mutation": False,
        "emits_act": False,
        "decision_authority": "KX108_ONLY",
    }


def _analysis(shadow: dict) -> dict:
    entry = shadow["state_entries"][0]
    return entry["payload"]["semantic_frame"]["structural_analysis"]


@pytest.mark.parametrize(
    ("language", "text", "expected_status", "source_sha256"),
    [
        ("fr", "Nous est prêts.", "INCOMPATIBLE", "fbd4f23c0231c32fb323b0093a85a1e9665ea14ee13146cd7c56aa78227544e1"),
        ("fr", "Elle sont partie.", "INCOMPATIBLE", "6852c43e8bb9944bd5e9fbb52c1f7a6d1019b58c3086fa50b44be3d1f70d7a40"),
        ("fr", "Je suis prêt.", "COMPATIBLE", "521b47db0c86f4fb2317ad33f7897422985901e4a862f0b0c5bfb2f9de42b74c"),
        ("fr", "Nous avons été prêts.", None, "ab1561db5b89763b01696f8278eafa1ca6a3054f07450ce0dabe43e34cf5dfa2"),
        ("en", "They is not ready.", "INCOMPATIBLE", "e08360d1082389ce4f652c119db2a3f181624bd85ff9fc1ebc2562b33e88d320"),
        ("en", "He don't know.", "INCOMPATIBLE", "be18e33cc2a5d3f7e8b9be46dcdaf1dcf58c2f6743f7c72a4e1797ae8ee53970"),
        ("en", "She is ready.", "COMPATIBLE", "ccb3f610efdd161f19717d3087c870c4d2c3ee6a3fbe27d6e0b133e13243bf76"),
        ("en", "We have been working.", "COMPATIBLE", "afc9fadf024eecb75263f80c0de233c16bfef860d5909c7dd117765ef225538c"),
    ],
)
def test_real_cognition_shadow_consumes_requested_fr_en_analysis(language, text, expected_status, source_sha256):
    shadow = run_cognition_shadow_with_memory(
        text, _snapshot(text), language=language
    )
    analysis = _analysis(shadow)

    assert analysis["language"] == language
    assert analysis["original"] == text
    assert shadow["input_text"] == text
    assert analysis["provenance"]["source_sha256"] == hashlib.sha256(text.encode("utf-8")).hexdigest()
    assert analysis["provenance"]["source_sha256"] == source_sha256
    semantic_frame = shadow["state_entries"][0]["payload"]["semantic_frame"]
    assert semantic_frame["boundary"]["decision_authority"] == "KX108_ONLY"
    assert analysis.get("verified_fact", analysis["boundary"].get("verified_fact", False)) is False
    assert all(item.get("verified_fact") is False for item in analysis["agreements"])
    assert shadow["boundary"]["readonly"] is True
    assert shadow["boundary"]["memory_write"] is False
    assert shadow["boundary"]["emits_act"] is False
    assert shadow["context_packet"]["schema"] == "B6_STATE_EXPLICIT_CONTEXT_PACKET_V1"
    assert isinstance(shadow["resolution_requests"], list)
    if expected_status is not None:
        assert analysis["agreements"]
        assert analysis["agreements"][0]["status"] == expected_status
    lexical_rows = [row for token in analysis["tokens"]
                    for row in token["nature_analyses"]]
    assert lexical_rows
    assert {row["lang"] for row in lexical_rows} == {language}


def test_shadow_unsupported_language_is_explicit_error_not_french_fallback():
    shadow = run_cognition_shadow_with_memory(
        "She is ready.", _snapshot("She is ready."), language="de"
    )
    entry = shadow["state_entries"][0]

    assert entry["state_type"] == "SENS_FRAME_ERROR"
    assert entry["status"] == "ERROR"
    assert entry["payload"]["error_type"] == "ValueError"
    assert "semantic_frame" not in entry["payload"]


def test_shadow_normalizes_explicit_language_code_case_without_text_detection():
    text = "She is ready."
    shadow = run_cognition_shadow_with_memory(
        text, _snapshot(text), language="EN"
    )

    assert _analysis(shadow)["language"] == "en"
    assert all(row["lang"] == "en"
               for token in _analysis(shadow)["tokens"]
               for row in token["nature_analyses"])


def test_public_brody_handler_passes_request_language_to_both_sens_boundaries():
    tree = ast.parse(ROUTE_SOURCE.read_text(encoding="utf-8"))
    shadow_calls = []
    b7_calls = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = node.func.id if isinstance(node.func, ast.Name) else None
        if name == "run_cognition_shadow_with_memory":
            shadow_calls.append(node)
        if name == "_sens_entries":
            b7_calls.append(node)

    assert len(shadow_calls) == 1
    assert len(b7_calls) == 1
    for call in (shadow_calls[0], b7_calls[0]):
        language = next((kw.value for kw in call.keywords if kw.arg == "language"), None)
        assert isinstance(language, ast.Attribute)
        assert isinstance(language.value, ast.Name) and language.value.id == "req"
        assert language.attr == "language"
