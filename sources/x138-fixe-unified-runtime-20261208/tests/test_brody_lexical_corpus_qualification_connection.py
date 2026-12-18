"""Offline lexical evidence: never semantic/factual authority or a model call."""
import socket
import unicodedata
import pytest
from periphery.language.lexical_calibrator import calibrate_lexical_knownness, calibrate_lexical_with_corpus
from periphery.language.unknown_qualifier import qualify_unknowns
from apps.obsidia_api import brody_pre_reasoning_adapter as adapter

QUESTION = "Comment une petite entreprise des Ardennes peut-elle utiliser l'intelligence artificielle pour gagner du temps sans gros budget ni compétences techniques ?"

@pytest.fixture(autouse=True)
def offline(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("NETWORK_FORBIDDEN")
    monkeypatch.setattr(socket.socket, "connect", forbidden)
    monkeypatch.setattr(socket, "create_connection", forbidden)


def qualify(text, **kw):
    lexical=calibrate_lexical_knownness(text, language="fr")
    return qualify_unknowns(user_message=text, language="fr", lexical_unknowns=lexical["unknowns"], **kw)


def test_exact_linkedin_question_reduces_only_lexical_debt():
    raw=calibrate_lexical_knownness(QUESTION, language="fr")["unknowns"]
    q=qualify(QUESTION)
    assert q["lexical_corpus_status"] == "READY"
    assert {"entreprise", "budget", "competences"} <= set(q["lexically_attested_unknowns"])
    assert "ardennes" in q["unresolved_unknowns"]
    assert len(q["unresolved_unknowns"]) < len(raw)
    assert q["verified_facts"] == []
    assert q["semantically_resolved_unknowns"] == []
    assert q["lexical_unknowns"] == raw

@pytest.mark.parametrize("text", ["rédaction", unicodedata.normalize("NFD", "rédaction"), "rédige", "entreprise budget"])
def test_original_accented_and_plain_attested_forms(text):
    q=qualify(text)
    assert q["lexically_attested_unknowns"]
    assert q["unresolved_unknowns"] == []
    assert all(not a["verified_fact"] for items in q["lexical_attestations"].values() for a in items)

@pytest.mark.parametrize("text", ["redaction", "redige", "competences"])
def test_no_guessed_accents_when_unattested(text):
    q=qualify(text)
    assert text in q["unresolved_unknowns"]

@pytest.mark.parametrize("text, token", [("Orange", "orange"), ("Lance", "lance"), ("Ardennes", "ardennes"), ("LinkedIn", "linkedin"), ("florvaxium", "florvaxium"), ("zzqvopaque987654", "zzqvopaque987654")])
def test_proper_referents_and_invented_symbols_stay_unknown(text, token):
    q=qualify(text)
    assert token in q["unresolved_unknowns"]
    assert token not in q["lexically_attested_unknowns"]

@pytest.mark.parametrize("field", ["conceptual_unknowns", "factual_unknowns"])
def test_explicit_semantic_or_factual_debt_wins_over_dictionary(field):
    q=qualify("entreprise", **{field:["entreprise"]})
    assert q["unresolved_unknowns"] == ["entreprise"]
    assert q["lexically_attested_unknowns"] == []
    assert q["verified_facts"] == []

@pytest.mark.parametrize("state", ["UNKNOWN", "UNRESOLVED", "AMBIGUOUS"])
def test_unresolved_entity_homograph_keeps_debt(state):
    q=qualify("lance", entities=[{"entity":"lance", "resolution_status":state}])
    assert q["unresolved_unknowns"] == ["lance"]


def test_corpus_unavailable_does_not_reuse_cached_attestation(monkeypatch, tmp_path):
    from periphery.language import lexical_corpus
    assert "entreprise" in qualify("entreprise")["lexically_attested_unknowns"]
    monkeypatch.setattr(lexical_corpus, "DB_PATH", tmp_path / "missing.db")
    q=qualify("entreprise")
    assert q["lexical_corpus_status"] != "READY"
    assert q["unresolved_unknowns"] == ["entreprise"]
    assert q["lexically_attested_unknowns"] == []


def test_invalid_pin_fails_closed(monkeypatch, tmp_path):
    from periphery.language import lexical_corpus
    wrong=tmp_path / "pin.json"; wrong.write_text("{}")
    monkeypatch.setattr(lexical_corpus, "CORPUS_PIN", wrong)
    assert lexical_corpus.corpus_identity() == {"status":"UNVERIFIED", "reason":"PIN_MISMATCH"}
    assert qualify("entreprise")["unresolved_unknowns"] == ["entreprise"]


def test_corpus_connection_is_readonly():
    from periphery.language import lexical_corpus
    conn=lexical_corpus._get_connection()
    assert conn.execute("PRAGMA query_only").fetchone()[0] == 1
    assert lexical_corpus.corpus_identity()["status"] == "READY"


def projection(ir):
    return {"ir_candidate": ir}

@pytest.mark.parametrize("malformed", [None, "entreprise", {"unexpected":True}, [None, {"unexpected":True}]])
def test_adapter_malformed_unknown_lists_are_not_iterated_as_characters(monkeypatch, malformed):
    monkeypatch.setattr(adapter, "build_existing_reverse_os_projection", lambda **kw: projection({"unknowns":malformed,"lexical_calibration":{"unknowns":malformed}}))
    result=adapter.build_brody_pre_reasoning_snapshot(user_message="entreprise", language="fr")
    q=result["unknown_qualification"]
    assert "e" not in q["conceptual_unknowns"]
    assert q["verified_facts"] == []

@pytest.mark.parametrize("field", ["unknowns", "conceptual_unknowns", "semantic_unknowns", "unresolved_references", "factual_unknowns"])
def test_adapter_preserves_typed_or_ir_only_unknowns(monkeypatch, field):
    ir={"unknowns":[], "lexical_calibration":{"unknowns":[]}, field:["entreprise"]}
    monkeypatch.setattr(adapter, "build_existing_reverse_os_projection", lambda **kw: projection(ir))
    result=adapter.build_brody_pre_reasoning_snapshot(user_message="entreprise", language="fr")
    assert "entreprise" in result["reasoning_directive"]["resolution_targets"]
    assert result["reasoning_directive"]["reasoning_mode"] == "RESOLVE_BEFORE_ASSERT"


def test_ambiguity_preserved_even_for_function_word(monkeypatch):
    monkeypatch.setattr(adapter, "build_existing_reverse_os_projection", lambda **kw: projection({"unresolved_references":["il"]}))
    r=adapter.build_brody_pre_reasoning_snapshot(user_message="il rédige",language="fr")
    assert "il" in r["reasoning_directive"]["resolution_targets"]

@pytest.mark.parametrize("verdict", ["HOLD", "BLOCK"])
def test_no_new_authority_or_override_for_held_request(verdict):
    r=adapter.build_brody_pre_reasoning_snapshot(user_message="entreprise florvaxium",language="fr",authority_snapshot={"decision":verdict})
    assert r["decision_authority"] == "KX108_ONLY"
    assert not r["allowed_to_decide"] and not r["allowed_to_act"]
    assert not r["emits_verdict"] and not r["memory_write"]
    assert "florvaxium" in r["reasoning_directive"]["resolution_targets"]


def test_contradictions_preserved_by_qualified_ir(monkeypatch):
    monkeypatch.setattr(adapter,"build_existing_reverse_os_projection",lambda **kw:projection({"contradictions":["x and not x"],"unknowns":["florvaxium"]}))
    r=adapter.build_brody_pre_reasoning_snapshot(user_message="entreprise florvaxium",language="fr")
    assert r["ir_candidate"]["contradictions"] == ["x and not x"]
    assert "florvaxium" in r["reasoning_directive"]["resolution_targets"]


def test_corpus_io_failure_preserves_unknowns(monkeypatch):
    from periphery.language import lexical_corpus
    def missing():
        raise OSError("SIMULATED_SOURCE_UNAVAILABLE")
    monkeypatch.setattr(lexical_corpus, "corpus_identity", missing)
    q=qualify("entreprise")
    assert q["lexical_corpus_status"] == "UNAVAILABLE"
    assert q["unresolved_unknowns"] == ["entreprise"]


def test_changed_database_digest_fails_closed_without_editing_database(monkeypatch):
    import io
    from pathlib import Path
    from periphery.language import lexical_corpus
    original=Path.open
    def simulated_open(path,*args,**kwargs):
        if path == lexical_corpus.DB_PATH and args == ("rb",):
            return io.BytesIO(b"CORRUPT_TEST_BYTES")
        return original(path,*args,**kwargs)
    monkeypatch.setattr(lexical_corpus, "_identity_cache", {})
    monkeypatch.setattr(Path, "open", simulated_open)
    assert lexical_corpus.corpus_identity() == {"status":"UNVERIFIED", "reason":"DATABASE_DIGEST_MISMATCH"}
    assert qualify("entreprise")["unresolved_unknowns"] == ["entreprise"]


def test_connection_rejects_writes_on_temporary_fixture(monkeypatch,tmp_path):
    import sqlite3,threading
    from periphery.language import lexical_corpus
    db=tmp_path / "fixture.db"
    with sqlite3.connect(db) as setup:
        setup.execute("CREATE TABLE fixture (id INTEGER)")
    before=db.read_bytes()
    monkeypatch.setattr(lexical_corpus, "DB_PATH", db)
    monkeypatch.setattr(lexical_corpus, "_local", threading.local())
    monkeypatch.setattr(lexical_corpus, "corpus_identity", lambda:{"status":"READY"})
    conn=lexical_corpus._get_connection()
    try:
        with pytest.raises(sqlite3.OperationalError):
            conn.execute("INSERT INTO fixture VALUES (1)")
    finally:
        conn.close()
    assert db.read_bytes() == before
