"""P6-H tests. Synthetic phonetics below are fixtures, never asserted French facts."""
import json
from pathlib import Path
from copy import deepcopy

import pytest

from app.semantic.lattice.french_grammar import parse_utterance
from app.semantic.lattice.freedict_phonetics import (
    PINNED_SHA256, SOURCE_URL, decode_freedict_pronunciation,
    extract_freedict_pronunciations, lookup_freedict_pronunciations,
)
from app.semantic.lattice.french_versification import (
    analyze_french_meter, analyze_french_rhymes, build_freedict_word_binding,
    build_french_versification_evidence,
)
from app.semantic.lattice.expressive_structures import project_expressive_structures
from app.semantic.lattice.communication import digest


ROOT = Path(__file__).resolve().parents[1]
TEI = ROOT / 'docs/evidence/p6_e_local_20261105/source/freedict_fra_eng.tei'
MANIFEST = ROOT / 'data/linguistic_corpus/DOWNLOAD_MANIFEST.json'


@pytest.fixture(scope='module')
def actual():
    source = next(row for row in json.loads(MANIFEST.read_text(encoding='utf-8'))
                  if row['id'] == 'freedict_fra_eng')
    return extract_freedict_pronunciations(TEI, source)


def _word_tokens(frame):
    return [row for row in frame.structural_analysis['tokens']
            if row.get('selected_nature') != 'PUNCTUATION']


def _actual_binding(frame, extraction, lemma, position):
    token = _word_tokens(frame)[position]
    record = lookup_freedict_pronunciations(extraction, lemma)[0]
    return build_freedict_word_binding(token['id'], lemma,
        decode_freedict_pronunciation(record))


def _fixture_binding(frame, token_position, lemma, raw, variant='fixture:v1'):
    token = _word_tokens(frame)[token_position]
    record = dict(lemma=lemma, language='fr', notation=None,
        source_id='freedict_fra_eng', source_version='0.4.1', source_date='2018-08-11',
        source_sha256=PINNED_SHA256, source_url=SOURCE_URL, license='GPL v2+',
        entry_ref=f'fixture:{lemma}', form_ref=f'fixture:{lemma}:form',
        variant_ref=variant, sense_refs=['fixture:sense'], raw_pronunciation=raw,
        pronunciation=raw, verification_status='SOURCE_SHA256_VERIFIED_NOTATION_UNVALIDATED')
    return build_freedict_word_binding(token['id'], lemma,
        decode_freedict_pronunciation(record))


def test_real_freedict_meter_is_conditional_and_preserves_source(actual):
    frame = parse_utterance('Adonis.')
    binding = _actual_binding(frame, actual, 'Adonis', 0)
    result = analyze_french_meter(frame, [binding])
    line = result['lines'][0]
    assert line['status'] == 'METRIC_CANDIDATE'
    assert line['count_candidates'] == [3]
    assert line['source_refs'][0]['source_id'] == 'freedict_fra_eng'
    assert line['source_refs'][0]['variant_ref'] == binding['variant_ref']
    assert result['confidence_status'].startswith('CONDITIONAL_ON_P6F')


def test_final_caduc_e_is_excluded_by_classical_rule_only_for_source_schwa_fixture():
    frame = parse_utterance('pate')
    binding = _fixture_binding(frame, 0, 'pate', 'patə')
    line = analyze_french_meter(frame, [binding])['lines'][0]
    assert line['status'] == 'METRIC_CANDIDATE'
    assert line['count_candidates'] == [1]
    assert 'CLASSICAL_FINAL_CADUC_E_NOT_COUNTED' in line['rules_applied']
    assert binding['syllabification']['raw_pronunciation'] == 'patə'


def test_caduc_e_before_source_vowel_is_elided_candidate():
    frame = parse_utterance('pate ami')
    bindings = [_fixture_binding(frame, 0, 'pate', 'patə'),
                _fixture_binding(frame, 1, 'ami', 'ami')]
    line = analyze_french_meter(frame, bindings)['lines'][0]
    assert line['count_candidates'] == [3]
    assert any(choice['rule'] == 'CLASSICAL_CADUC_E_ELISION_BEFORE_SOURCE_VOWEL'
               for alternative in line['alternatives'] for choice in alternative['word_choices'])


def test_h_boundary_preserves_elision_alternatives():
    frame = parse_utterance('pate homme')
    bindings = [_fixture_binding(frame, 0, 'pate', 'patə'),
                _fixture_binding(frame, 1, 'homme', 'om')]
    line = analyze_french_meter(frame, bindings)['lines'][0]
    assert line['status'] == 'METRIC_ALTERNATIVES'
    assert line['count_candidates'] == [2, 3]
    assert any('H_ASPIRE_OR_MUET_UNRESOLVED' in choice['rule']
               for alternative in line['alternatives'] for choice in alternative['word_choices'])


def test_hiatus_diaeresis_and_syneresis_remain_count_alternatives():
    frame = parse_utterance('ai')
    binding = _fixture_binding(frame, 0, 'ai', 'ai')
    line = analyze_french_meter(frame, [binding])['lines'][0]
    assert line['status'] == 'METRIC_ALTERNATIVES'
    assert line['count_candidates'] == [1, 2]


def test_internal_orthographic_e_does_not_get_aligned_by_guess():
    frame = parse_utterance('demande')
    binding = _fixture_binding(frame, 0, 'demande', 'dəmɑ̃d')
    line = analyze_french_meter(frame, [binding])['lines'][0]
    assert line['status'] == 'METRIC_UNRESOLVED'
    assert line['reason'] == 'INTERNAL_ORTHOGRAPHIC_E_ALIGNMENT_UNRESOLVED'


def test_contemporary_mode_without_contextual_speech_evidence_is_unresolved():
    frame = parse_utterance('Adonis.')
    binding = _fixture_binding(frame, 0, 'Adonis', 'adoni')
    line = analyze_french_meter(frame, [binding], convention='CONTEMPORARY_FRENCH')['lines'][0]
    assert line['status'] == 'METRIC_UNRESOLVED'
    assert line['reason'] == 'CONTEMPORARY_SCHWA_REQUIRES_CONTEXTUAL_PRONUNCIATION_EVIDENCE'


def test_automatic_or_incomplete_token_bindings_are_not_assumed():
    frame = parse_utterance('Adonis ami')
    result = analyze_french_meter(frame, [_fixture_binding(frame, 0, 'Adonis', 'adoni')])
    assert result['lines'][0]['status'] == 'METRIC_UNRESOLVED'
    assert result['lines'][0]['missing_token_refs']


def test_valid_metric_variant_does_not_hide_unresolved_variant():
    frame = parse_utterance('Adonis')
    valid = _fixture_binding(frame, 0, 'Adonis', 'adoni', variant='fixture:valid')
    unresolved = _fixture_binding(frame, 0, 'Adonis', 'adoni#', variant='fixture:unknown-symbol')
    line = analyze_french_meter(frame, [valid, unresolved])['lines'][0]
    assert line['status'] == 'METRIC_UNRESOLVED'
    assert line['count_candidates'] == [3]
    assert line['unresolved_variants'] == [dict(
        token_ref=valid['token_ref'], variant_ref='fixture:unknown-symbol',
        reason='SYLLABIFICATION_COUNT_UNRESOLVED')]


def test_real_freedict_rhyme_tail_is_candidate_and_quality_is_not_certified(actual):
    frame = parse_utterance('Adonis\nami')
    bindings = [_actual_binding(frame, actual, 'Adonis', 0),
                _actual_binding(frame, actual, 'ami', 1)]
    result = analyze_french_rhymes(frame, bindings)
    pair = result['stanzas'][0]['pairwise'][0]
    assert pair['status'] == 'RHYME_CANDIDATE'
    assert pair['alternatives'][0]['left_tail'] == [{'symbol': 'i', 'modifiers': []}]
    assert pair['alternatives'][0]['quality'] == 'RHYME_QUALITY_UNRESOLVED'
    assert pair['alternatives'][0]['candidate_shared_tail_symbol_count'] == 1
    assert result['poetic_rhyme_certified'] is False
    assert pair['alternatives'][0]['source_refs'][0]['source_id'] == 'freedict_fra_eng'


def test_unresolved_final_variant_remains_visible_beside_rhyme_candidate(actual):
    frame = parse_utterance('Adonis\nami')
    bindings = [_actual_binding(frame, actual, 'Adonis', 0),
                _actual_binding(frame, actual, 'ami', 1),
                _fixture_binding(frame, 1, 'ami', 'ami#', variant='fixture:unknown-symbol')]
    result = analyze_french_rhymes(frame, bindings)
    stanza = result['stanzas'][0]
    pair = stanza['pairwise'][0]
    assert result['line_endings'][1]['status'] == 'RHYME_UNRESOLVED'
    assert any(row['status'] == 'RHYME_UNRESOLVED'
               and row['variant_ref'] == 'fixture:unknown-symbol'
               for row in result['line_endings'][1]['alternatives'])
    assert pair['status'] == 'RHYME_UNRESOLVED'
    assert stanza['status'] == 'RHYME_SCHEME_UNRESOLVED'
    assert stanza['scheme_candidates'] == ['AA']


def test_similar_spellings_do_not_override_phonetic_mismatch_fixture():
    frame = parse_utterance('chat\nchats')
    bindings = [_fixture_binding(frame, 0, 'chat', 'ʃa'),
                _fixture_binding(frame, 1, 'chats', 'ʃi')]
    pair = analyze_french_rhymes(frame, bindings)['stanzas'][0]['pairwise'][0]
    assert pair['status'] == 'NO_RHYME_CANDIDATE'
    assert pair['alternatives'][0]['left_tail'] != pair['alternatives'][0]['right_tail']


def test_feminine_masculine_mismatch_remains_unresolved_fixture():
    frame = parse_utterance('pate\npat')
    bindings = [_fixture_binding(frame, 0, 'pate', 'patə'),
                _fixture_binding(frame, 1, 'pat', 'pat')]
    pair = analyze_french_rhymes(frame, bindings)['stanzas'][0]['pairwise'][0]
    assert pair['status'] == 'RHYME_GENDER_UNRESOLVED'


def test_blank_lines_bound_stanzas_and_patterns_remain_candidates_fixture():
    frame = parse_utterance('Adonis\nami\n\nAdonis\nami')
    bindings = [_fixture_binding(frame, i, lemma, pronunciation,
                  variant=f'fixture:{i}') for i, (lemma, pronunciation) in enumerate(
                  [('Adonis', 'adoni'), ('ami', 'ami'), ('Adonis', 'adoni'), ('ami', 'ami')])]
    result = analyze_french_rhymes(frame, bindings)
    assert [stanza['line_refs'] for stanza in result['stanzas']] == [
        ['line:1', 'line:2'], ['line:4', 'line:5']]
    assert all(stanza['scheme_candidates'] == ['AA'] for stanza in result['stanzas'])
    assert all(stanza['status'] == 'RHYME_SCHEME_CANDIDATE' for stanza in result['stanzas'])


def test_h3_projects_candidates_with_text_and_p1_structure_binding(actual):
    frame = parse_utterance('Adonis\nami')
    bindings = [_actual_binding(frame, actual, 'Adonis', 0),
                _actual_binding(frame, actual, 'ami', 1)]
    packet = build_french_versification_evidence(frame, bindings)
    before = digest(frame.structural_analysis)
    projection = project_expressive_structures(frame, french_versification_evidence=packet)
    assert projection['verse']['french_versification_status']['meter'] == 'METRIC_CANDIDATE'
    assert projection['verse']['french_versification_status']['rhyme'] == 'RHYME_CANDIDATE'
    assert projection['verse']['french_rhyme_schemes'][0]['scheme_candidates'] == ['AA']
    assert projection['verse']['french_versification_provenance']['p1_structure_sha256'] == before
    assert projection['devices'] == []
    assert digest(frame.structural_analysis) == before


def test_h3_rejects_wrong_text_or_p1_snapshot_and_default_projection_is_unchanged(actual):
    frame = parse_utterance('Adonis')
    bindings = [_actual_binding(frame, actual, 'Adonis', 0)]
    packet = build_french_versification_evidence(frame, bindings)
    with pytest.raises(ValueError, match='P6_INVALID_PHONETIC_EVIDENCE'):
        project_expressive_structures(parse_utterance('Adonis!'),
            french_versification_evidence=packet)
    bad_p1 = dict(packet, p1_structure_sha256='0' * 64)
    with pytest.raises(ValueError, match='P6_INVALID_PHONETIC_EVIDENCE'):
        project_expressive_structures(frame, french_versification_evidence=bad_p1)
    baseline = project_expressive_structures(frame)
    assert 'french_versification_status' not in baseline['verse']


def test_h3_rejects_incomplete_source_provenance(actual):
    frame = parse_utterance('Adonis')
    packet = build_french_versification_evidence(
        frame, [_actual_binding(frame, actual, 'Adonis', 0)])
    broken = deepcopy(packet)
    broken['provenance']['source_refs'] = []
    with pytest.raises(ValueError, match='P6_INVALID_PHONETIC_EVIDENCE'):
        project_expressive_structures(frame, french_versification_evidence=broken)


def test_h3_recomputes_nested_claims_and_rejects_forged_certification(actual):
    frame = parse_utterance('Adonis')
    packet = build_french_versification_evidence(
        frame, [_actual_binding(frame, actual, 'Adonis', 0)])
    forged_metric = deepcopy(packet)
    forged_metric['meter']['lines'][0]['count_candidates'] = [999]
    forged_metric['lines'][0]['metric']['count_candidates'] = [999]
    with pytest.raises(ValueError, match='P6_INVALID_PHONETIC_EVIDENCE'):
        project_expressive_structures(frame, french_versification_evidence=forged_metric)
    forged_rhyme = deepcopy(packet)
    forged_rhyme['rhyme']['poetic_rhyme_certified'] = True
    with pytest.raises(ValueError, match='P6_INVALID_PHONETIC_EVIDENCE'):
        project_expressive_structures(frame, french_versification_evidence=forged_rhyme)


def test_forged_p6g_payload_and_mismatched_lemma_binding_are_rejected():
    frame = parse_utterance('Adonis')
    binding = _fixture_binding(frame, 0, 'Adonis', 'adoni')
    changed = dict(binding)
    changed['syllabification'] = dict(binding['syllabification'], vowel_segment_count=99)
    with pytest.raises(ValueError, match='P6_H_P6G_PAYLOAD_MISMATCH'):
        analyze_french_meter(frame, [changed])
    wrong = dict(binding, lemma='ami')
    with pytest.raises(ValueError, match='P6_H_BINDING_PROVENANCE_MISMATCH'):
        analyze_french_meter(frame, [wrong])
