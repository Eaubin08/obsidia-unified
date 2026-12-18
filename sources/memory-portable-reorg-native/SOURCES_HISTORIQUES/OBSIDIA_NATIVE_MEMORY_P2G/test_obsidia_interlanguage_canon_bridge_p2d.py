import pytest
from obsidia_interlanguage_canon_bridge_p2d import (
    load_canon_readonly, canonical_alias_candidates, propose_canon_relation_context,
)


def _canon(tmp_path):
    import json
    path = tmp_path / "canon.json"
    path.write_text(json.dumps({
        "schema": "OBSIDIA_REVERSE_OS_INTERLANGUAGE_TRANSDUCTION_V1",
        "authority": {"decision_authority": "KX108_ONLY", "readonly": True},
        "concepts": [{"id": "memory", "fr": "Mémoire", "en": "Memory",
                      "hanzi": "记忆", "domain": ["memory"]}],
    }, ensure_ascii=False), encoding="utf-8")
    return path


def test_p2d_exact_alias_and_non_sovereign_projection(tmp_path):
    loaded = load_canon_readonly(_canon(tmp_path))
    assert canonical_alias_candidates(loaded, field="fr", value="mémoire")[0]["concept_id"] == "memory"
    context = propose_canon_relation_context(
        loaded, concept_id="memory", source_field="fr", target_field="hanzi")
    assert context.target_representation == "记忆"
    assert context.fidelity_status == "UNVERIFIED"
    assert context.provenance.startswith("sha256:")


def test_p2d_missing_alias_and_invalid_field_fail_closed(tmp_path):
    loaded = load_canon_readonly(_canon(tmp_path))
    assert canonical_alias_candidates(loaded, field="fr", value="n'existe pas") == []
    with pytest.raises(ValueError, match="INTERLANGUAGE_INVALID_ALIAS_REQUEST"):
        canonical_alias_candidates(loaded, field="binary", value="0101")
    with pytest.raises(ValueError, match="INTERLANGUAGE_CONCEPT_NOT_FOUND"):
        propose_canon_relation_context(loaded, concept_id="missing", source_field="fr", target_field="en")


def test_p2d_invalid_canon_rejected(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="INTERLANGUAGE_CANON_CONTRACT_FAILURE"):
        load_canon_readonly(path)
