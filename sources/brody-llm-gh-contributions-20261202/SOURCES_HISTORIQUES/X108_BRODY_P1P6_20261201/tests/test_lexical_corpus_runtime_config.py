"""C2 corpus-path and fail-closed tests. Temporary databases are synthetic fixtures."""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
from pathlib import Path

import pytest

from app.semantic.lattice import lexical_corpus as app_corpus
from apps.obsidia_api.p1p6_advisory import build_linguistic_advisory
from periphery.language import lexical_corpus as corpus


def _write_pinned_fixture(root: Path, monkeypatch, *, wrong_database_sha: bool = False) -> Path:
    data = root / "data" / "linguistic_corpus"
    data.mkdir(parents=True)
    db_path = data / "lexicon.db"
    conn = sqlite3.connect(db_path)
    conn.execute("""CREATE TABLE inflections (
        id INTEGER PRIMARY KEY, surface_form TEXT NOT NULL, lemma TEXT NOT NULL,
        lang TEXT NOT NULL, pos TEXT NOT NULL, mood TEXT, tense TEXT, person TEXT,
        number TEXT, gender TEXT, morpho_tag TEXT, source_id TEXT NOT NULL
    )""")
    conn.executemany(
        "INSERT INTO inflections VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
        [
            (1, "suis", "suivre", "fr", "verb", "indicative", "present", "1", "sg", "", "V;IND;PRS;1;SG", "unimorph_fra"),
            (2, "suis", "être", "fr", "verb", "indicative", "present", "1", "sg", "", "verb;indicative;present;1;sg", "morphalou_3_1"),
        ],
    )
    conn.commit()
    conn.close()

    manifest = b'{"fixture":"synthetic-only"}'
    ingestion = b'{"fixture":"synthetic-only"}'
    (data / "MANIFEST.json").write_bytes(manifest)
    (data / "INGESTION_REPORT.json").write_bytes(ingestion)
    db_sha = hashlib.sha256(db_path.read_bytes()).hexdigest()
    pin = {
        "database_path": "data/linguistic_corpus/lexicon.db",
        "database_bytes": db_path.stat().st_size,
        "database_sha256": "0" * 64 if wrong_database_sha else db_sha,
        "manifest_sha256": hashlib.sha256(manifest).hexdigest(),
        "ingestion_report_sha256": hashlib.sha256(ingestion).hexdigest(),
    }
    raw_pin = json.dumps(pin, sort_keys=True, separators=(",", ":")).encode("utf-8")
    pin_path = data / "PRE_REASONING_CORPUS_PIN_V1.json"
    pin_path.write_bytes(raw_pin)

    monkeypatch.setattr(corpus, "ROOT", root)
    monkeypatch.setattr(corpus, "DB_PATH", db_path)
    monkeypatch.setattr(corpus, "CORPUS_PIN", pin_path)
    monkeypatch.setattr(corpus, "CORPUS_PIN_SHA256", hashlib.sha256(raw_pin).hexdigest())
    monkeypatch.setattr(corpus, "_EXTERNAL_CORPUS_CONFIGURED", True)
    monkeypatch.setattr(corpus, "_CORPUS_CONFIGURATION_ERROR", None)
    corpus._identity_cache.clear()
    monkeypatch.setattr(app_corpus, "DB_PATH", db_path)
    app_corpus.lookup_surface_form.cache_clear()
    return db_path


@pytest.fixture(autouse=True)
def _clear_corpus_state():
    conn = getattr(corpus._local, "conn", None)
    if conn is not None:
        conn.close()
    corpus._local.conn = None
    corpus._local.conn_identity = None
    corpus._identity_cache.clear()
    corpus.lookup_surface_form.cache_clear()
    app_corpus.lookup_surface_form.cache_clear()
    yield
    conn = getattr(corpus._local, "conn", None)
    if conn is not None:
        conn.close()
    corpus._local.conn = None
    corpus._local.conn_identity = None
    corpus._identity_cache.clear()
    corpus.lookup_surface_form.cache_clear()
    app_corpus.lookup_surface_form.cache_clear()


def test_corpus_path_configuration_is_optional_and_requires_absolute_path(tmp_path, monkeypatch):
    local, external, error = corpus._resolve_database_path(tmp_path, "")
    assert local == tmp_path / "data" / "linguistic_corpus" / "lexicon.db"
    assert external is False and error is None

    configured, external, error = corpus._resolve_database_path(tmp_path, "relative/lexicon.db")
    assert configured == Path("relative/lexicon.db")
    assert external is True
    assert error == "CONFIGURED_DATABASE_PATH_NOT_ABSOLUTE"
    monkeypatch.setattr(corpus, "DB_PATH", configured)
    monkeypatch.setattr(corpus, "_EXTERNAL_CORPUS_CONFIGURED", external)
    monkeypatch.setattr(corpus, "_CORPUS_CONFIGURATION_ERROR", error)
    assert corpus.corpus_identity() == {"status": "UNVERIFIED", "reason": error}
    assert app_corpus._get_connection() is None


@pytest.mark.skipif(not os.getenv("BRODY_LEXICAL_CORPUS_PATH"), reason="requires the verified external corpus path")
def test_usb_corpus_identity_and_morphological_alternatives_are_preserved():
    configured = Path(os.environ["BRODY_LEXICAL_CORPUS_PATH"]).resolve()
    assert corpus._EXTERNAL_CORPUS_CONFIGURED is True
    assert corpus.DB_PATH.resolve() == configured
    assert app_corpus.DB_PATH.resolve() == configured

    identity = corpus.corpus_identity()
    assert identity["status"] == "READY"
    assert identity["database_sha256"] == "a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd"
    assert identity["pin_sha256"] == corpus.CORPUS_PIN_SHA256

    analyses = app_corpus.lookup_surface_form("suis", lang="fr")
    assert {item.lemma for item in analyses} >= {"suivre", "être"}
    assert {item.source_id for item in analyses} >= {"morphalou_3_1", "unimorph_fra"}
    assert app_corpus.lookup_surface_form("__brody_unknown_form_6f4b__", lang="fr") == ()

    conn = app_corpus._get_connection()
    assert conn is not None
    assert conn.execute("PRAGMA query_only").fetchone()[0] == 1
    assert "mode=ro&immutable=1" in corpus._connection_uri()
    assert not any(Path(str(configured) + suffix).exists() for suffix in ("-wal", "-shm", "-journal"))


def test_invalid_database_digest_fails_closed(tmp_path, monkeypatch):
    _write_pinned_fixture(tmp_path, monkeypatch, wrong_database_sha=True)
    identity = corpus.corpus_identity()
    assert identity == {"status": "UNVERIFIED", "reason": "DATABASE_DIGEST_MISMATCH"}
    assert app_corpus._get_connection() is None


def test_resource_absent_or_removed_before_open_returns_hold(tmp_path, monkeypatch):
    db_path = _write_pinned_fixture(tmp_path, monkeypatch)
    assert corpus.corpus_identity()["status"] == "READY"
    db_path.unlink()
    assert corpus.corpus_identity()["status"] == "UNAVAILABLE"
    assert app_corpus._get_connection() is None
    assert app_corpus.lookup_surface_form("suis", lang="fr") == ()


def test_unavailable_corpus_makes_advisory_hold_without_erasing_candidates(tmp_path, monkeypatch):
    _write_pinned_fixture(tmp_path, monkeypatch)
    db_path = corpus.DB_PATH
    db_path.unlink()
    monkeypatch.setenv("BRODY_P1P6_ADVISORY_ENABLED", "1")
    tei = os.getenv("BRODY_TEST_FREEDICT_PATH")
    if not tei:
        pytest.skip("requires the pinned FreeDict TEI test resource")
    monkeypatch.setenv("BRODY_FREEDICT_TEI_PATH", tei)

    result = build_linguistic_advisory("Je suis ici.", "fr")
    assert result["status"] == "HOLD"
    assert result["reason"] == "P1_LEXICAL_CORPUS_UNAVAILABLE"
    assert result["summary"]["p1_corpus"]["status"] == "HOLD"
    assert "P1_LEXICAL_CORPUS_UNAVAILABLE" in result["uncertainties"]
    assert result["summary"]["lexical_candidate_count"] > 0
    assert result["summary"]["p1_corpus"]["verified_fact"] is False


def test_sqlite_open_failure_is_fail_closed(tmp_path, monkeypatch):
    _write_pinned_fixture(tmp_path, monkeypatch)

    def fail_open(*args, **kwargs):
        raise sqlite3.OperationalError("synthetic inaccessible database")

    monkeypatch.setattr(corpus.sqlite3, "connect", fail_open)
    assert corpus.corpus_identity()["status"] == "READY"
    assert app_corpus._get_connection() is None
    assert app_corpus.lookup_surface_form("suis", lang="fr") == ()


@pytest.mark.skipif(not os.getenv("BRODY_LEXICAL_CORPUS_PATH"), reason="requires the verified external corpus path")
def test_real_advisory_propagates_corpus_provenance_and_stays_ambiguous(monkeypatch):
    monkeypatch.setenv("BRODY_P1P6_ADVISORY_ENABLED", "1")
    tei = os.getenv("BRODY_TEST_FREEDICT_PATH")
    if not tei:
        pytest.skip("requires the pinned FreeDict TEI test resource")
    monkeypatch.setenv("BRODY_FREEDICT_TEI_PATH", tei)

    result = build_linguistic_advisory("Je suis ici.", "fr")
    identity = corpus.corpus_identity()
    assert result["status"] == "AMBIGUOUS"
    assert result["summary"]["p1_corpus"] == {
        "status": "READY",
        "database_sha256": identity["database_sha256"],
        "pin_sha256": identity["pin_sha256"],
        "verified_fact": False,
    }
    assert "P1_LEXICAL_CORPUS_UNAVAILABLE" not in result["uncertainties"]
    assert result["summary"]["lexical_candidate_count"] > 0
