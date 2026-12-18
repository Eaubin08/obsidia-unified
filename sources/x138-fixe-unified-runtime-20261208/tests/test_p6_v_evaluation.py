"""Synthetic unit tests for the P6-V evaluator; not linguistic reference data."""

import csv
import hashlib
import gzip
from pathlib import Path

import pytest

from tools.evaluate_brody_p6_v import (
    decoded_sequence,
    documented_ipa_value_sequence,
    metric_summary,
    parse_lexik_phone,
    public_summary,
    select_reference_rows,
    verify_reference_files,
    wilson_interval,
)


def _write_gzip_tsv(path: Path, columns, rows):
    with gzip.open(path, "wt", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def test_parse_plain_lexik_ipa_and_syllable_dots():
    assert parse_lexik_phone("ʃɑ̃.sɔ̃") == {
        "phonemes": ["ʃ", "ɑ̃", "s", "ɔ̃"], "boundaries": [2],
    }
    assert parse_lexik_phone("pə.ti") == {
        "phonemes": ["p", "ə", "t", "i"], "boundaries": [2],
    }


@pytest.mark.parametrize("value", ["", ".a", "a.", "a..b", "{e|ɛ}", "a[t]", "a‿b", "xyz"])
def test_parse_rejects_contextual_or_unknown_phone_syntax(value):
    assert parse_lexik_phone(value) is None


def test_decoded_sequence_preserves_nasalized_vowel_symbol():
    decoded = {
        "status": "DECODED_CANDIDATE",
        "decoded_phonemes": [
            {"symbol": "ʃ", "modifiers": []},
            {"symbol": "ɔ", "modifiers": ["nasalized"]},
        ],
    }
    assert decoded_sequence(decoded) == ["ʃ", "ɔ̃"]


def test_decoded_sequence_abstains_on_partial_or_malformed_input():
    assert decoded_sequence({"status": "PARTIAL", "decoded_phonemes": []}) is None
    assert decoded_sequence({"status": "DECODED_CANDIDATE", "decoded_phonemes": [{}]}) is None


def test_ipa_value_comparison_uses_only_documented_glyph_alias():
    assert documented_ipa_value_sequence(["g", "a"]) == documented_ipa_value_sequence(["ɡ", "a"])
    assert documented_ipa_value_sequence(["ʀ"]) != documented_ipa_value_sequence(["ʁ"])
    assert documented_ipa_value_sequence(["e\u0303"]) == documented_ipa_value_sequence(["\u1ebd"])


def test_metric_summary_separates_coverage_from_conditional_precision():
    result = metric_summary(total=10, emitted=6, correct=4, errors=2, abstained=4)
    assert result["coverage"] == 0.6
    assert result["conditional_precision"] == pytest.approx(4 / 6, abs=0.0001)
    assert result["conditional_error_rate"] == pytest.approx(2 / 6, abs=0.0001)
    assert result["wilson_95_conditional_precision"] is None


def test_public_summary_drops_per_reference_rows():
    source = {"metrics": {"n": 3}, "sample_details": [{"surface": "fixture"}]}
    public = public_summary(source)
    assert "sample_details" not in public
    assert public["metrics"] == {"n": 3}
    assert "fixture" not in repr(public)


def test_wilson_interval_only_for_samples_of_at_least_30():
    assert wilson_interval(4, 10) is None
    low, high = wilson_interval(24, 30)
    assert 0 < low < 0.8 < high < 1


def test_sample_selection_is_deterministic_and_joins_independent_sources(tmp_path):
    forms = tmp_path / "forms.tsv.gz"
    provenance = tmp_path / "provenance.tsv.gz"
    form_rows = []
    provenance_rows = []
    for index, surface in enumerate(("ambre", "brume", "cloche", "drap", "encre")):
        form_rows.append({
            "ortho": surface, "lemme": surface, "id_lemme": f"{surface}#NOUN",
            "upos": "NOUN", "multext": "", "phone": "a.ma", "alignement": "",
            "orthocode": "", "composition": "", "freq_opensubtitles": "1",
            "freq_wikipedia": "1", "freq_gutenberg": "1", "parts_opensubtitles": "1",
            "parts_wikipedia": "1", "parts_gutenberg": "1", "confiance": "A",
        })
        provenance_rows.append({
            "ortho": surface, "lemme": surface, "upos": "NOUN", "phone": "a.ma",
            "confiance": "A", "sources": "source_a,source_b", "candidates": "",
            "regles": "", "corrections": "", "marques": "",
            "controle_morphalou": "", "confiance_sans_controle": "A",
            "provenance_proprietes": "",
        })
    _write_gzip_tsv(forms, list(form_rows[0]), form_rows)
    _write_gzip_tsv(provenance, list(provenance_rows[0]), provenance_rows)
    first = select_reference_rows(forms, provenance, 3)
    second = select_reference_rows(forms, provenance, 3)
    assert [row["surface"] for row in first] == [row["surface"] for row in second]
    assert len(first) == 3
    assert all(row["analyses"][0]["reference_sources"] == ["source_a", "source_b"]
               for row in first)


def test_sample_offset_selects_deterministic_disjoint_rank_window(tmp_path):
    forms = tmp_path / "forms.tsv.gz"
    provenance = tmp_path / "provenance.tsv.gz"
    form_rows = []
    provenance_rows = []
    for surface in ("ambre", "brume", "cloche", "drap", "encre"):
        form_rows.append({
            "ortho": surface, "lemme": surface, "id_lemme": f"{surface}#NOUN",
            "upos": "NOUN", "multext": "", "phone": "a.ma", "alignement": "",
            "orthocode": "", "composition": "", "freq_opensubtitles": "1",
            "freq_wikipedia": "1", "freq_gutenberg": "1", "parts_opensubtitles": "1",
            "parts_wikipedia": "1", "parts_gutenberg": "1", "confiance": "A",
        })
        provenance_rows.append({
            "ortho": surface, "lemme": surface, "upos": "NOUN", "phone": "a.ma",
            "confiance": "A", "sources": "source_a,source_b", "candidates": "",
            "regles": "", "corrections": "", "marques": "",
            "controle_morphalou": "", "confiance_sans_controle": "A",
            "provenance_proprietes": "",
        })
    _write_gzip_tsv(forms, list(form_rows[0]), form_rows)
    _write_gzip_tsv(provenance, list(provenance_rows[0]), provenance_rows)
    first = select_reference_rows(forms, provenance, 2)
    fresh = select_reference_rows(forms, provenance, 2, sample_offset=2)
    fresh_repeat = select_reference_rows(forms, provenance, 2, sample_offset=2)
    assert len(first) == len(fresh) == 2
    assert {row["surface"] for row in first}.isdisjoint(
        {row["surface"] for row in fresh})
    assert [row["surface"] for row in fresh] == [row["surface"] for row in fresh_repeat]


def test_sample_selection_replaces_provenance_rejected_candidate_by_rank(tmp_path):
    forms = tmp_path / "forms.tsv.gz"
    provenance = tmp_path / "provenance.tsv.gz"
    surfaces = ("ambre", "brume", "cloche", "drap", "encre")
    form_rows = []
    provenance_rows = []
    for surface in surfaces:
        form_rows.append({
            "ortho": surface, "lemme": surface, "id_lemme": f"{surface}#NOUN",
            "upos": "NOUN", "multext": "", "phone": "a.ma", "alignement": "",
            "orthocode": "", "composition": "", "freq_opensubtitles": "1",
            "freq_wikipedia": "1", "freq_gutenberg": "1", "parts_opensubtitles": "1",
            "parts_wikipedia": "1", "parts_gutenberg": "1", "confiance": "A",
        })
        provenance_rows.append({
            "ortho": surface, "lemme": surface, "upos": "NOUN", "phone": "a.ma",
            "confiance": "A", "sources": "source_a,source_b", "candidates": "",
            "regles": "", "corrections": "", "marques": "",
            "controle_morphalou": "", "confiance_sans_controle": "A",
            "provenance_proprietes": "",
        })
    _write_gzip_tsv(forms, list(form_rows[0]), form_rows)
    first_ranked = min(surfaces, key=lambda value: hashlib.sha256(value.encode()).digest())
    provenance_rows = [row for row in provenance_rows if row["ortho"] != first_ranked]
    _write_gzip_tsv(provenance, list(provenance_rows[0]), provenance_rows)
    expected = sorted((value for value in surfaces if value != first_ranked),
                      key=lambda value: hashlib.sha256(value.encode()).digest())[:2]
    selected = select_reference_rows(forms, provenance, 2)
    assert [row["surface"] for row in selected] == expected


def test_reference_verification_rejects_unpinned_data(tmp_path):
    for name in ("lexik_formes_mots.tsv.gz", "lexik_provenance.tsv.gz", "LICENSE", "checksums.sha256"):
        (tmp_path / name).write_bytes(b"synthetic fixture")
    with pytest.raises(ValueError, match="REFERENCE_SHA256_MISMATCH"):
        verify_reference_files(tmp_path)
