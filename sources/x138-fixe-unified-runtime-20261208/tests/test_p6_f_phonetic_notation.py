"""P6-F notation tests. Real-source checks are separate from synthetic fixtures."""
import json
from pathlib import Path

import pytest

from app.semantic.lattice.freedict_phonetics import (
    build_freedict_notation_inventory, compare_freedict_sound_candidates,
    compare_freedict_variant_sets, decode_freedict_pronunciation,
    extract_freedict_pronunciations, lookup_freedict_pronunciations,
)

ROOT = Path(__file__).resolve().parents[1]
TEI = ROOT / 'docs/evidence/p6_e_local_20261105/source/freedict_fra_eng.tei'
MANIFEST = ROOT / 'data/linguistic_corpus/DOWNLOAD_MANIFEST.json'


def _source():
    return next(row for row in json.loads(MANIFEST.read_text(encoding='utf-8'))
                if row['id'] == 'freedict_fra_eng')


@pytest.fixture(scope='module')
def actual():
    """Actual pinned FreeDict TEI; not a synthetic fixture."""
    return extract_freedict_pronunciations(TEI, _source())


def _synthetic(raw, *, normalized=None):
    return dict(source_id='freedict_fra_eng', language='fr',
        source_sha256='de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114',
        source_version='0.4.1', verification_status='SOURCE_SHA256_VERIFIED_NOTATION_UNVALIDATED',
        lemma='fixture', raw_pronunciation=raw,
        pronunciation=raw if normalized is None else normalized)


def test_actual_verified_source_inventory_and_raw_text(actual):
    inventory = build_freedict_notation_inventory(actual)
    assert inventory['pronunciation_count'] == 8293
    assert inventory['unique_codepoints'] == 43
    assert inventory['records_differing_from_p6e_normalized_field'] == 0
    assert inventory['source_sha256'] == _source()['sha256']
    lion = lookup_freedict_pronunciations(actual, 'lion')[0]
    assert lion['raw_pronunciation'] == lion['pronunciation']
    decoded = decode_freedict_pronunciation(lion)
    assert decoded['status'] == 'DECODED_CANDIDATE'
    assert decoded['provenance']['source_sha256'] == lion['source_sha256']
    assert decoded['provenance']['entry_ref'] == lion['entry_ref']
    assert decoded['provenance']['variant_ref'] == lion['variant_ref']


def test_real_terminal_comparison_is_only_symbol_comparison(actual):
    lion = decode_freedict_pronunciation(lookup_freedict_pronunciations(actual, 'lion')[0])
    liquid = decode_freedict_pronunciation(lookup_freedict_pronunciations(actual, 'liquide')[0])
    result = compare_freedict_sound_candidates(lion, liquid)
    assert result['status'] == 'CANDIDATE_SYMBOL_COMPARISON'
    assert result['terminal_segment_equal'] is False
    assert result['rhyme_established'] is False
    assert result['meter_established'] is False


def test_documented_vowel_nasalization_and_stress_are_preserved():
    decoded = decode_freedict_pronunciation(_synthetic('ˈɑ̃'))
    assert decoded['status'] == 'DECODED_CANDIDATE'
    assert decoded['decoded_phonemes'][0]['modifiers'] == ['nasalized']
    assert decoded['stress_markers'][0]['before_segment_index'] == 0
    assert decoded['raw_pronunciation'] == 'ˈɑ̃'


@pytest.mark.parametrize('raw', ['aˈ̃', 'a ̃', 'a?̃'])
def test_combining_tilde_must_be_adjacent_to_its_vowel(raw):
    decoded = decode_freedict_pronunciation(_synthetic(raw))
    assert decoded['status'] != 'DECODED_CANDIDATE'


@pytest.mark.parametrize('raw', ['(abc)', 'ni ... ni', 'x', 'ɑ̃̃', '̃ɑ'])
def test_unknown_or_ambiguous_symbols_never_become_full_decode(raw):
    assert decode_freedict_pronunciation(_synthetic(raw))['status'] != 'DECODED_CANDIDATE'


def test_glyphs_are_not_canonicalized():
    ascii_g = decode_freedict_pronunciation(_synthetic('g'))
    script_g = decode_freedict_pronunciation(_synthetic('ɡ'))
    assert ascii_g['decoded_phonemes'][0]['symbol'] == 'g'
    assert script_g['decoded_phonemes'][0]['symbol'] == 'ɡ'
    compared = compare_freedict_sound_candidates(ascii_g, script_g)
    assert compared['sequence_equal'] is False
    assert compared['terminal_segment_equal'] is False


def test_declared_unknown_notation_is_not_decoded_as_ipa():
    record = _synthetic('a')
    record['notation'] = 'UNKNOWN-X'
    decoded = decode_freedict_pronunciation(record)
    assert decoded['status'] == 'UNRESOLVED'
    assert decoded['decoded_phonemes'] == []


def test_variants_retain_conflicting_results():
    left = [decode_freedict_pronunciation(_synthetic('a')),
            decode_freedict_pronunciation(_synthetic('i'))]
    right = [decode_freedict_pronunciation(_synthetic('a'))]
    result = compare_freedict_variant_sets(left, right)
    assert result['status'] == 'AMBIGUOUS_VARIANTS'
    assert len(result['comparisons']) == 2
    assert result['sequence_equal'] is None
    assert result['terminal_segment_equal'] is None


def test_variants_with_common_terminal_do_not_claim_terminal_result_if_sequence_conflicts():
    left = [decode_freedict_pronunciation(_synthetic('a')),
            decode_freedict_pronunciation(_synthetic('ba'))]
    right = [decode_freedict_pronunciation(_synthetic('a'))]
    result = compare_freedict_variant_sets(left, right)
    assert result['status'] == 'AMBIGUOUS_VARIANTS'
    assert result['terminal_segment_equal'] is None
