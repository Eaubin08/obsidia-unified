"""Targeted acceptance tests for the isolated Lexique 4.00 reader."""
from __future__ import annotations

import ast
import csv
import hashlib
import io
import json
import os
from pathlib import Path

import pytest

from app.semantic.lattice import lexique400_adapter as adapter


STAGING = Path(os.environ["LOCALAPPDATA"]) / "Obsidia" / "resource_staging" / "Brody_P6_R2_Lexique400"
TSV = STAGING / "Lexique400.tsv"
README = STAGING / "README-Lexique.txt"
DB = Path("data/linguistic_corpus/lexicon.db")
DB_SHA256 = "a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd"


@pytest.fixture(scope="module")
def real_index():
    return adapter.load_lexique400(TSV, README)


def make_row(surface="fixture", lemma="fixture", *, cgram="NOM", legacy="fiks.tyʁ",
             ipa="fikstyʁ", syllables="fik-styʁ", syllable_count="2"):
    values = [""] * adapter.EXPECTED_COLUMNS
    fields = dict(zip(adapter.EXPECTED_HEADER, values))
    fields.update({
        "1_Mot": surface,
        "2_Phono": legacy,
        "3_Phono_IPA": ipa,
        "4_Lemme": lemma,
        "5_Cgram": cgram,
        "6_CgramOrtho": cgram,
        "14_IsLem": "1",
        "16_NbPhons": "7",
        "20_CVPhono": "CVC.CV",
        "22_VoisPhono": "3",
        "25_SyllPhono": syllables,
        "26_SyllNb": syllable_count,
        "27_SyllCV": "CVC.CV",
    })
    return tuple(fields[key] for key in adapter.EXPECTED_HEADER)


def synthetic_index(*rows):
    resource = {
        "source_id": adapter.SOURCE_ID,
        "version": adapter.SOURCE_VERSION,
        "url": adapter.SOURCE_URL,
        "filename": adapter.SOURCE_FILENAME,
        "bytes": adapter.SOURCE_BYTES,
        "sha256": adapter.SOURCE_SHA256,
        "license": adapter.LICENSE,
        "attribution": adapter.ATTRIBUTION,
        "integrity_status": "SYNTHETIC_TEST_FIXTURE",
    }
    return adapter._make_index(adapter.EXPECTED_HEADER, rows, resource,
                               verification_marker=None)


def synthetic_lookup(index, surface_form, **kwargs):
    return adapter._lookup_candidates(index, surface_form, **kwargs)


def test_resource_identity_and_real_row_count(real_index):
    assert real_index.row_count == adapter.EXPECTED_ROWS
    assert real_index.resource["source_id"] == "lexique_fr_400"
    assert real_index.resource["version"] == "4.00"
    assert real_index.resource["sha256"] == adapter.SOURCE_SHA256
    assert real_index.resource["integrity_status"] == "SOURCE_SHA256_VERIFIED"
    with pytest.raises(TypeError):
        real_index.resource["documentation"]["sha256"] = "tampered"


def test_missing_tsv_or_readme_fails_closed(tmp_path):
    with pytest.raises(adapter.Lexique400Error, match="RESOURCE_MISSING"):
        adapter.load_lexique400(tmp_path / "missing.tsv", README)
    with pytest.raises(adapter.Lexique400Error, match="RESOURCE_MISSING"):
        adapter.load_lexique400(TSV, tmp_path / "missing-readme.txt")


def test_wrong_sha_fails_closed():
    with pytest.raises(adapter.Lexique400Error, match="RESOURCE_SHA256_MISMATCH"):
        adapter._verify_file(TSV, expected_bytes=adapter.SOURCE_BYTES,
                             expected_sha256="0" * 64,
                             size_error="RESOURCE_SIZE_MISMATCH",
                             sha_error="RESOURCE_SHA256_MISMATCH")


def test_wrong_size_fails_before_hash():
    with pytest.raises(adapter.Lexique400Error, match="RESOURCE_SIZE_MISMATCH"):
        adapter._verify_file(TSV, expected_bytes=1,
                             expected_sha256=adapter.SOURCE_SHA256,
                             size_error="RESOURCE_SIZE_MISMATCH",
                             sha_error="RESOURCE_SHA256_MISMATCH")


def test_invalid_utf8_returns_typed_failure(tmp_path, monkeypatch):
    payload = b"\xff\xfeinvalid"
    bad_tsv = tmp_path / "invalid.tsv"
    bad_tsv.write_bytes(payload)
    monkeypatch.setattr(adapter, "SOURCE_BYTES", len(payload))
    monkeypatch.setattr(adapter, "SOURCE_SHA256", hashlib.sha256(payload).hexdigest())
    monkeypatch.setattr(adapter, "EXPECTED_ROWS", 1)
    with pytest.raises(adapter.Lexique400Error, match="RESOURCE_UTF8_INVALID"):
        adapter.load_lexique400(bad_tsv, README)


def test_invalid_header_and_width_block_parser():
    with pytest.raises(adapter.Lexique400Error, match="RESOURCE_SCHEMA_BLOCKED"):
        adapter._parse_tsv_stream(io.StringIO("wrong\theader\n"), expected_rows=1)
    row = make_row()
    stream = io.StringIO("\t".join(adapter.EXPECTED_HEADER) + "\n" +
                         "\t".join(row[:-1]) + "\n")
    with pytest.raises(adapter.Lexique400Error, match="RESOURCE_SCHEMA_BLOCKED"):
        adapter._parse_tsv_stream(stream, expected_rows=1)


def test_streaming_index_retains_all_source_columns_and_stable_row_refs():
    row = list(make_row("stream", "stream-lemma", ipa="stream-ipa"))
    row[adapter.EXPECTED_HEADER.index("37_Err_FLP")] = "retained"
    stream = io.StringIO("\t".join(adapter.EXPECTED_HEADER) + "\n" +
                         "\t".join(row) + "\n")
    header, grouped, row_count = adapter._parse_tsv_index_stream(stream, expected_rows=1)
    assert header == adapter.EXPECTED_HEADER
    assert row_count == 1
    assert tuple(grouped) == ("stream",)
    ordinal, source_record, projected = grouped["stream"][0]
    assert ordinal == 1
    assert len(projected) == len(adapter._OUTPUT_FIELDS)
    assert projected[adapter._OUTPUT_FIELDS.index("3_Phono_IPA")] == "stream-ipa"
    decoded = adapter._decode_tsv_row(source_record)
    assert len(decoded) == adapter.EXPECTED_COLUMNS
    assert decoded[adapter.EXPECTED_HEADER.index("3_Phono_IPA")] == "stream-ipa"
    assert decoded[adapter.EXPECTED_HEADER.index("37_Err_FLP")] == "retained"


def test_streaming_index_roundtrips_quoted_tsv_separator():
    row = list(make_row("surface", "surface-lemma"))
    row[adapter.EXPECTED_HEADER.index("1_Mot")] = "quoted\tsurface"
    row_stream = io.StringIO(newline="")
    csv.writer(row_stream, delimiter="\t", lineterminator="\n").writerow(row)
    payload = "\t".join(adapter.EXPECTED_HEADER) + "\n" + row_stream.getvalue()
    _, grouped, row_count = adapter._parse_tsv_index_stream(io.StringIO(payload), expected_rows=1)
    assert row_count == 1
    ordinal, source_record, projected = grouped["quoted\tsurface"][0]
    assert ordinal == 1
    assert projected[adapter._OUTPUT_FIELDS.index("1_Mot")] == "quoted\tsurface"
    assert adapter._decode_tsv_row(source_record) == tuple(row)


def test_public_loader_fails_closed_on_duplicate_and_separator_mutations(tmp_path):
    source = TSV.read_bytes()
    lines = source.splitlines(keepends=True)
    first_by_length = {}
    duplicate_pair = None
    for line_index, line in enumerate(lines[1:], start=1):
        previous = first_by_length.get(len(line))
        if previous is not None and lines[previous] != line:
            duplicate_pair = previous, line_index
            break
        first_by_length.setdefault(len(line), line_index)
    assert duplicate_pair is not None
    first, second = duplicate_pair
    lines[second] = lines[first]
    duplicate_path = tmp_path / "duplicate-same-size.tsv"
    duplicate_path.write_bytes(b"".join(lines))
    assert duplicate_path.stat().st_size == adapter.SOURCE_BYTES
    with pytest.raises(adapter.Lexique400Error, match="RESOURCE_SHA256_MISMATCH"):
        adapter.load_lexique400(duplicate_path, README)

    changed_separator = bytearray(source)
    header_end = source.index(b"\n") + 1
    separator = source.index(b"\t", header_end)
    changed_separator[separator] = ord(",")
    separator_path = tmp_path / "changed-separator-same-size.tsv"
    separator_path.write_bytes(changed_separator)
    assert separator_path.stat().st_size == adapter.SOURCE_BYTES
    with pytest.raises(adapter.Lexique400Error, match="RESOURCE_SHA256_MISMATCH"):
        adapter.load_lexique400(separator_path, README)


def test_utf8_and_unicode_surface_preserved():
    row = make_row(surface="e\u0301té", lemma="été")
    index = synthetic_index(row)
    result = synthetic_lookup(index, "ÉTÉ")
    assert result["status"] == "CANDIDATE"
    assert result["candidates"][0]["surface_form"] == "e\u0301té"
    assert result["candidates"][0]["lookup_normalization"] == "UNICODE_NFC_CASEFOLD"
    assert result["candidates"][0]["phonology"]["ipa_field_raw"] == "fikstyʁ"


def test_public_lookup_rejects_synthetic_unverified_index():
    index = synthetic_index(make_row("x", "x"))
    with pytest.raises(adapter.Lexique400Error, match="RESOURCE_INDEX_UNVERIFIED"):
        adapter.lookup_lexique400(index, "x")


def test_homographs_and_analyses_are_not_collapsed():
    index = synthetic_index(
        make_row("x", "lemma-a", cgram="NOM", ipa="ɛks"),
        make_row("x", "lemma-b", cgram="VER", ipa="iks"),
    )
    result = synthetic_lookup(index, "x")
    assert result["status"] == "AMBIGUOUS"
    assert len(result["candidates"]) == 2
    assert [c["lemma_candidate"] for c in result["candidates"]] == ["lemma-a", "lemma-b"]
    assert len({c["source_provenance"]["entry_ref"] for c in result["candidates"]}) == 2


def test_missing_phonology_is_explicit_not_invented():
    index = synthetic_index(make_row("sans-son", "sans-son", legacy="", ipa="",
                                     syllables="", syllable_count=""))
    candidate = synthetic_lookup(index, "sans-son")["candidates"][0]
    assert candidate["phonology"]["legacy_raw"] is None
    assert candidate["phonology"]["ipa_field_raw"] is None
    assert candidate["phonology"]["syllabification_raw"] is None
    assert candidate["phonology"]["status"] == "RAW_ONLY"
    assert "PHONOLOGICAL_FIELD_MISSING" in candidate["uncertainties"]
    assert candidate["phonology"]["decoding_performed"] is False


def test_all_relevant_source_fields_and_provenance_are_retained():
    candidate = synthetic_lookup(
        synthetic_index(make_row("a", "lemma-a")), "a", token_ref="p1:0",
        text_span=(0, 1), p1_lemma_candidates=("lemma-a",),
    )["candidates"][0]
    assert candidate["source_fields"]["3_Phono_IPA"] == "fikstyʁ"
    assert candidate["source_fields"]["30_MorphoBase"] == ""
    assert candidate["source_provenance"]["source_id"] == "lexique_fr_400"
    assert candidate["source_provenance"]["source_sha256"] == adapter.SOURCE_SHA256
    assert candidate["source_provenance"]["entry_ref"] == "row:1"
    assert candidate["source_provenance"]["variant_ref"] == "row:1"
    assert candidate["match_method"] == "P1_LEXICAL_CANDIDATE"
    assert set(candidate["match_methods"]) == {"EXACT_SURFACE", "P1_LEXICAL_CANDIDATE"}
    assert "P1_LEMMAS_REMAIN_CANDIDATES" in candidate["uncertainties"]


def test_variant_rows_remain_independent_and_stable():
    index = synthetic_index(
        make_row("variante", "lem", ipa="v1"),
        make_row("variante", "lem", ipa="v2"),
    )
    one = synthetic_lookup(index, "variante")
    two = synthetic_lookup(index, "variante")
    assert one == two
    json.dumps(one, ensure_ascii=False)
    assert one["status"] == "AMBIGUOUS"
    assert [c["phonology"]["ipa_field_raw"] for c in one["candidates"]] == ["v1", "v2"]
    assert [c["source_provenance"]["variant_ref"] for c in one["candidates"]] == ["row:1", "row:2"]


def test_real_mari_marie_mariee_candidates_are_preserved(real_index):
    expected = {"mari": (1, "CANDIDATE"), "marie": (2, "AMBIGUOUS"), "mari\u00e9": (3, "AMBIGUOUS")}
    for surface, (count, status) in expected.items():
        result = adapter.lookup_lexique400(real_index, surface)
        assert len(result["candidates"]) == count
        assert result["status"] == status
        assert len({c["source_provenance"]["entry_ref"] for c in result["candidates"]}) == count
        assert all(c["phonology"]["status"] == "RAW_ONLY" for c in result["candidates"])
    assert {c["phonology"]["ipa_field_raw"] for c in
            adapter.lookup_lexique400(real_index, "mari")["candidates"]} == {"maʁi"}
    assert {c["lemma_candidate"] for c in
            adapter.lookup_lexique400(real_index, "marie")["candidates"]} == {"mari", "marier"}
    assert {c["phonology"]["ipa_field_raw"] for c in
            adapter.lookup_lexique400(real_index, "mari\u00e9")["candidates"]} == {"maʁje"}


def test_unmatched_surface_returns_explicit_unresolved(real_index):
    result = adapter.lookup_lexique400(real_index, "forme-inconnue")
    assert result["status"] == "UNRESOLVED"
    assert result["match_method"] == "NONE"
    assert result["candidates"] == []
    assert result["uncertainties"] == ["NO_EXACT_SURFACE_MATCH"]


def test_candidate_and_input_limits_fail_closed():
    too_many = synthetic_index(*(make_row("dup", f"l{i}") for i in range(65)))
    with pytest.raises(adapter.Lexique400Error, match="CANDIDATE_LIMIT_EXCEEDED"):
        synthetic_lookup(too_many, "dup")
    with pytest.raises(adapter.Lexique400Error, match="QUERY_INVALID"):
        synthetic_lookup(too_many, "x" * 56)
    with pytest.raises(adapter.Lexique400Error, match="TOKEN_SPAN_INVALID"):
        synthetic_lookup(too_many, "dup", text_span=(3, 2))
    with pytest.raises(adapter.Lexique400Error, match="P1_LEMMA_CANDIDATES_INVALID"):
        synthetic_lookup(too_many, "dup", p1_lemma_candidates=tuple("x" for _ in range(65)))


def test_field_length_limit_blocks_parser():
    row = list(make_row("x", "x"))
    row[adapter.EXPECTED_HEADER.index("1_Mot")] = "x" * 26
    stream = io.StringIO("\t".join(adapter.EXPECTED_HEADER) + "\n" +
                         "\t".join(row) + "\n")
    with pytest.raises(adapter.Lexique400Error, match="RESOURCE_LIMIT_EXCEEDED"):
        adapter._parse_tsv_stream(stream, expected_rows=1)


def test_adapter_has_no_runtime_or_database_dependency():
    source = Path(adapter.__file__).read_text(encoding="utf-8")
    tree = ast.parse(source)
    imports = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module)
    assert not any(name.startswith(("app.", "apps.")) for name in imports)
    assert "sqlite3" not in imports
    assert "data/linguistic_corpus/lexicon.db" not in source


def test_canonical_database_is_unchanged_by_lookup(real_index):
    digest = hashlib.sha256()
    with DB.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    assert digest.hexdigest() == DB_SHA256
    result = adapter.lookup_lexique400(real_index, "mari")
    assert result["status"] == "CANDIDATE"
    digest = hashlib.sha256()
    with DB.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    assert digest.hexdigest() == DB_SHA256
