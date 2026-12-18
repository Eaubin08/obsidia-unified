"""P6-G tests. Synthetic symbol strings are explicit fixtures; source checks use pinned TEI."""
import json
from pathlib import Path

import pytest

from app.semantic.lattice.freedict_phonetics import (
    decode_freedict_pronunciation, extract_freedict_pronunciations,
    lookup_freedict_pronunciations,
)
from app.semantic.lattice.phonetic_prosody import (
    analyze_freedict_final_sounds, analyze_freedict_syllabification,
    analyze_freedict_terminal_sequence_scheme,
    compare_freedict_final_sounds, compare_freedict_final_variant_sets,
)


ROOT = Path(__file__).resolve().parents[1]
TEI = ROOT / 'docs/evidence/p6_e_local_20261105/source/freedict_fra_eng.tei'
MANIFEST = ROOT / 'data/linguistic_corpus/DOWNLOAD_MANIFEST.json'
SHA = 'de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114'
URL = 'https://raw.githubusercontent.com/freedict/fd-dictionaries/master/fra-eng/fra-eng.tei'


def _synthetic(raw, *, lemma='fixture', variant='fixture:v1', notation=None):
    """Synthetic P6-F result; not a real or asserted French pronunciation."""
    record = dict(lemma=lemma, language='fr', notation=notation,
        source_id='freedict_fra_eng', source_version='0.4.1', source_date='2018-08-11',
        source_sha256=SHA, source_url=URL, license='GPL v2+', entry_ref='fixture:entry',
        form_ref='fixture:form', variant_ref=variant, sense_refs=['fixture:sense'],
        source_codepoint='fixture', raw_pronunciation=raw, pronunciation=raw,
        verification_status='SOURCE_SHA256_VERIFIED_NOTATION_UNVALIDATED')
    return decode_freedict_pronunciation(record)


@pytest.fixture(scope='module')
def actual():
    """Real local FreeDict TEI, SHA-pinned by the existing manifest."""
    source = next(row for row in json.loads(MANIFEST.read_text(encoding='utf-8'))
                  if row['id'] == 'freedict_fra_eng')
    return extract_freedict_pronunciations(TEI, source)


def test_single_vowel_has_separate_phonetic_and_metric_counts():
    result = analyze_freedict_syllabification(_synthetic('a'))
    assert result['status'] == 'SYLLABIFICATION_SUPPORTED'
    assert result['vowel_segment_count'] == 1
    assert result['nucleus_grouping_count_range'] == [1, 1]
    assert result['phonetic_syllable_count_candidates'] == [1]
    assert result['metric_syllable_count'] is None
    assert len(result['syllables']) == 1


def test_single_intervocalic_consonant_gets_french_forward_candidate():
    result = analyze_freedict_syllabification(_synthetic('bata'))
    assert result['status'] == 'SYLLABIFICATION_SUPPORTED'
    assert result['phonetic_syllable_count_candidates'] == [2]
    interval = result['intervocalic_boundary_candidates'][0]
    assert interval['kind'] == 'SINGLE_INTERVOCALIC_CONSONANT'
    assert interval['choices'][0]['onset_indices'] == [2]
    assert interval['choices'][0]['coda_indices'] == []
    assert result['syllables'][1]['onset'][0]['symbol'] == 't'


def test_multiconsonant_cluster_keeps_every_cut_candidate():
    result = analyze_freedict_syllabification(_synthetic('aksta'))
    assert result['status'] == 'SYLLABIFICATION_ALTERNATIVES'
    interval = result['intervocalic_boundary_candidates'][0]
    assert interval['kind'] == 'INTERVOCALIC_CONSONANT_CLUSTER'
    assert [choice['coda_count'] for choice in interval['choices']] == [0, 1, 2, 3]
    assert result['syllables'] is None
    assert result['syllable_count_model_candidates'] == [2]
    assert result['phonetic_syllable_count_candidates'] is None


def test_adjacent_vowels_are_not_assumed_to_be_diphthong_or_hiatus():
    result = analyze_freedict_syllabification(_synthetic('ai'))
    assert result['status'] == 'SYLLABIFICATION_ALTERNATIVES'
    assert result['nucleus_grouping_count_range'] == [1, 2]
    assert result['syllable_count_model_candidates'] == [1, 2]
    assert result['phonetic_syllable_count_candidates'] is None
    assert result['syllables'] is None
    assert result['syllabification_alternatives'][0]['choices'] == [
        'SHARED_NUCLEUS_CANDIDATE', 'SEPARATE_NUCLEI_CANDIDATE']


def test_glide_between_vowels_is_not_silently_assigned():
    result = analyze_freedict_syllabification(_synthetic('aja'))
    assert result['status'] == 'SYLLABIFICATION_ALTERNATIVES'
    assert result['intervocalic_boundary_candidates'][0]['kind'] == 'GLIDE_CONTEXT'
    assert any(choice.get('kind') == 'GLIDE_NUCLEUS_AFFILIATION'
               for choice in result['intervocalic_boundary_candidates'][0]['choices'])


@pytest.mark.parametrize('raw', ['ja', 'aj'])
def test_edge_glide_role_remains_alternative(raw):
    syllables = analyze_freedict_syllabification(_synthetic(raw))
    assert syllables['status'] == 'SYLLABIFICATION_ALTERNATIVES'
    assert any(item['kind'].endswith('GLIDE_ROLE')
               for item in syllables['edge_cluster_uncertainties'])
    assert syllables['phonetic_syllable_count_candidates'] is None
    endings = analyze_freedict_final_sounds(_synthetic(raw))
    assert endings['final_nucleus_candidate'] is None
    assert endings['rhyme_status'] == 'RHYME_UNRESOLVED'


def test_partial_or_unsupported_f_decoding_remains_unresolved():
    partial = analyze_freedict_syllabification(_synthetic('ax'))
    assert partial['status'] == 'SYLLABIFICATION_UNRESOLVED'
    assert partial['reason'] == 'P6F_DECODING_NOT_COMPLETE'
    unknown_notation = analyze_freedict_syllabification(
        _synthetic('a', notation='UNKNOWN-X'))
    assert unknown_notation['status'] == 'SYLLABIFICATION_UNRESOLVED'
    assert analyze_freedict_syllabification(None)['reason'] == 'PRONUNCIATION_MISSING'


def test_forged_source_identity_or_malformed_f_payload_is_rejected():
    decoded = _synthetic('a')
    forged = dict(decoded)
    forged['provenance'] = dict(decoded['provenance'], source_sha256='0' * 64)
    with pytest.raises(ValueError, match='P6_G_PROVENANCE_INVALID'):
        analyze_freedict_syllabification(forged)
    malformed = dict(decoded, documented_notation=None)
    with pytest.raises(ValueError, match='P6_G_P6F_DECODING_MISMATCH'):
        analyze_freedict_final_sounds(malformed)


def test_variant_references_are_not_merged():
    first = analyze_freedict_syllabification(_synthetic('a', variant='entry:a'))
    second = analyze_freedict_syllabification(_synthetic('i', variant='entry:b'))
    assert first['variant_ref'] == 'entry:a'
    assert second['variant_ref'] == 'entry:b'
    assert first['vowel_nucleus_candidates'][0]['symbol'] != second['vowel_nucleus_candidates'][0]['symbol']


def test_real_freedict_lion_is_a_conditional_nucleus_candidate(actual):
    decoded = decode_freedict_pronunciation(lookup_freedict_pronunciations(actual, 'lion')[0])
    result = analyze_freedict_syllabification(decoded)
    assert result['source_id'] == 'freedict_fra_eng'
    assert result['entry_ref'] == decoded['provenance']['entry_ref']
    assert result['variant_ref'] == decoded['provenance']['variant_ref']
    assert result['vowel_segment_count'] == 1
    assert result['metric_syllable_count'] is None
    assert result['confidence_status'].startswith('CONDITIONAL_ON_P6F')


def test_identical_terminal_segments_and_sequences_do_not_certify_rhyme():
    left = analyze_freedict_final_sounds(_synthetic('pa', lemma='fixture-a'))
    right = analyze_freedict_final_sounds(_synthetic('ta', lemma='fixture-b'))
    compared = compare_freedict_final_sounds(left, right)
    assert compared['terminal_segment_match'] == 'TERMINAL_SEGMENT_MATCH'
    assert compared['final_nucleus_match'] == 'FINAL_NUCLEUS_MATCH'
    assert compared['final_sequence_match'] == 'FINAL_SEQUENCE_MATCH'
    assert compared['rhyme_status'] == 'RHYME_UNRESOLVED'
    assert compared['poetic_rhyme_established'] is False


def test_different_sounds_are_compared_even_when_fixture_spellings_look_close():
    left = analyze_freedict_final_sounds(_synthetic('ʃa', lemma='chat'))
    right = analyze_freedict_final_sounds(_synthetic('ʃi', lemma='chats'))
    result = compare_freedict_final_sounds(left, right)
    assert result['final_sequence_match'] == 'NO_MATCH'
    assert result['poetic_rhyme_established'] is False


def test_different_spellings_can_have_the_same_candidate_sound_tail():
    left = analyze_freedict_final_sounds(_synthetic('bo', lemma='beau'))
    right = analyze_freedict_final_sounds(_synthetic('do', lemma='mot-fixture'))
    assert compare_freedict_final_sounds(left, right)['final_sequence_match'] == 'FINAL_SEQUENCE_MATCH'


def test_adjacent_final_vowels_make_final_nucleus_unresolved():
    result = analyze_freedict_final_sounds(_synthetic('bai'))
    assert result['final_nucleus_candidate'] is None
    assert len(result['final_nucleus_candidates']) == 2
    assert result['final_vowel_to_end_sequence'] == [{'symbol': 'i', 'modifiers': []}]


def test_variant_pairs_are_retained_and_conflicting_summary_is_withheld():
    left = [analyze_freedict_final_sounds(_synthetic('a', variant='left:a')),
            analyze_freedict_final_sounds(_synthetic('i', variant='left:i'))]
    right = [analyze_freedict_final_sounds(_synthetic('a', variant='right:a'))]
    result = compare_freedict_final_variant_sets(left, right)
    assert result['status'] == 'AMBIGUOUS_VARIANTS'
    assert len(result['comparisons']) == 2
    assert result['final_sequence_match'] == 'UNRESOLVED'


@pytest.mark.parametrize('tails,expected', [
    (['a', 'a'], 'AA'),
    (['a', 'i', 'a', 'i'], 'ABAB'),
    (['a', 'a', 'i', 'i'], 'AABB'),
    (['a', 'i', 'i', 'a'], 'ABBA'),
])
def test_line_schemes_are_terminal_sequence_candidates_only(tails, expected):
    lines = [{'line_ref': f'line:{i + 1}',
              'alternatives': [analyze_freedict_final_sounds(_synthetic(tail))]}
             for i, tail in enumerate(tails)]
    result = analyze_freedict_terminal_sequence_scheme(lines)
    assert result['status'] == 'TERMINAL_SEQUENCE_SCHEME_CANDIDATE'
    assert result['terminal_sequence_patterns'] == [expected]
    assert result['rhyme_scheme_established'] is False
    assert result['rhyme_status'] == 'RHYME_UNRESOLVED'


def test_variant_lines_keep_multiple_scheme_candidates():
    lines = [dict(line_ref='line:1', alternatives=[
        analyze_freedict_final_sounds(_synthetic('a')),
        analyze_freedict_final_sounds(_synthetic('i'))]),
        dict(line_ref='line:2', alternatives=[analyze_freedict_final_sounds(_synthetic('a'))])]
    result = analyze_freedict_terminal_sequence_scheme(lines)
    assert result['status'] == 'ALTERNATIVE_TERMINAL_SEQUENCE_SCHEMES'
    assert result['terminal_sequence_patterns'] == ['AA', 'AB']


def test_incomplete_line_endings_or_excessive_variants_do_not_select_a_scheme():
    unresolved = analyze_freedict_final_sounds(_synthetic('ax'))
    result = analyze_freedict_terminal_sequence_scheme([
        dict(line_ref='line:1', alternatives=[unresolved])])
    assert result['status'] == 'UNRESOLVED'
    too_many = [{'line_ref': f'line:{i}', 'alternatives': [
        analyze_freedict_final_sounds(_synthetic(tail)) for tail in ('a', 'i', 'o', 'u')]}
        for i in range(1, 6)]
    bounded = analyze_freedict_terminal_sequence_scheme(too_many)
    assert bounded['status'] == 'UNRESOLVED'
    assert 'WITHOUT_TRUNCATION' in bounded['reason']


def test_real_freedict_endings_keep_source_and_only_compare_candidates(actual):
    lion = analyze_freedict_final_sounds(
        decode_freedict_pronunciation(lookup_freedict_pronunciations(actual, 'lion')[0]))
    liquid = analyze_freedict_final_sounds(
        decode_freedict_pronunciation(lookup_freedict_pronunciations(actual, 'liquide')[0]))
    compared = compare_freedict_final_sounds(lion, liquid)
    assert lion['provenance']['source_sha256'] == SHA
    assert compared['status'] == 'CANDIDATE_SOUND_COMPARISON'
    assert compared['final_sequence_match'] == 'NO_MATCH'
    assert compared['poetic_rhyme_established'] is False
