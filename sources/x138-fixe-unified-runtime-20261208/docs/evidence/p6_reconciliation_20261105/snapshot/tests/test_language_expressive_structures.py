from copy import deepcopy
import pytest
from app.semantic.lattice.french_grammar import parse_utterance
from app.semantic.lattice.meaning_modifiers import project_meaning_modifiers
from app.semantic.lattice.expressive_structures import (
    project_expressive_structures, analyze_verse_form, verify_composition)


def project(text):
    return project_expressive_structures(parse_utterance(text))


@pytest.mark.parametrize('text', [
    'Ses yeux brillent comme des étoiles.',
    'Les lanternes brillent comme des soleils.',
])
def test_comparisons_keep_unresolved_shared_property(text):
    r = project(text)
    candidates = [d for d in r['devices'] if d['kind'] == 'COMPARISON']
    assert candidates
    for d in candidates:
        assert d['status'] == 'UNRESOLVED'
        assert d['common_property'] is None
        assert 'LITERAL_COMPARISON' in d['alternatives']
        assert d['compared_group_candidates']
        assert d['attachment_status'] == 'UNRESOLVED'
        assert d['comparator']['token_refs']
        for span in d['marker']['spans']:
            assert text[slice(*span)] == 'comme'


@pytest.mark.parametrize('text', [
    'Comme Paul arrive, Nadia part.', 'Paul travaille comme Marie travaille.',
    'Paul part. Comme des étoiles.', 'Comme des étoiles.',
    'Paul comme.', 'Paul arrive.',
])
def test_no_comparison_from_marker_alone(text):
    assert not [d for d in project(text)['devices'] if d['kind'] == 'COMPARISON']


@pytest.mark.parametrize('text', [
    'Cet homme est un lion.', 'Le vent murmure dans les arbres.',
    "Je t'ai attendu une éternité.", "Ce n'est pas mauvais.",
    'Une obscure clarté.', 'Boire un verre.', 'Une voile arrive.',
    'Cette pierre rêve en silence.',
])
def test_no_semantic_figure_or_trait_invented(text):
    r = project(text)
    assert r['literal_readings'][0]['status'] == 'LITERAL_CANDIDATE'
    assert all(d['kind'] in {'COMPARISON', 'LEXICAL_OPPOSITION'} for d in r['devices'])
    assert not any(d.get('verified_fact') for d in r['devices'])
    assert 'NO_FIGURATIVE_INTERPRETATION_SELECTED' in r['uncertainties']


@pytest.mark.parametrize('text', ["Ce n'est pas mauvais.", 'Paul peut ne pas partir.',
    'Si Paul arrive, Nadia partira.', 'Paul dit : « Nadia doit partir. »'])
def test_native_projection_immutable_and_scope_preserved(text):
    frame = parse_utterance(text)
    before = deepcopy(frame)
    p5 = project_meaning_modifiers(frame)
    r = project_expressive_structures(frame)
    assert frame == before
    assert r['native_meaning'] == p5
    assert r['literal_readings'][0]['operators'] == p5['operators']
    for flag in ('execution_authorized', 'memory_write', 'canonical_write'):
        assert r['boundary'][flag] is False
    assert r['boundary']['decision_authority'] == 'KX108_ONLY'


def test_absent_corpus_antonyms_do_not_become_opposition():
    r = project('Le jour et la nuit.')
    assert not [d for d in r['devices'] if d['kind'] == 'LEXICAL_OPPOSITION']


def test_sourced_opposition_interface_fixture_only(monkeypatch):
    from app.semantic.lattice import expressive_structures as module
    from app.semantic.lattice.lexical_corpus import SenseDefinition
    sense = SenseDefinition('jour', 'fr', 'noun', 'fixture:opposition',
        'synthetic relation', antonyms=['nuit'], source_id='TEST_FIXTURE')
    monkeypatch.setattr(module, 'get_senses_and_synonyms',
                        lambda key: (sense,) if key == 'jour' else ())
    oppositions = [d for d in project('Le jour et la nuit.')['devices']
                   if d['kind'] == 'LEXICAL_OPPOSITION']
    assert oppositions
    assert all(d['lexical_evidence'] == sense.to_dict() for d in oppositions)
    assert all(d['interpretation'] == 'LEXICAL_RELATION_ONLY' for d in oppositions)


def test_real_corpus_multiword_provenance():
    r = project('À condition que Paul parte.')
    matches = [e for e in r['expressions'] if e['text'].casefold() == 'à condition que']
    assert matches
    sources = {s['source_id'] for e in matches for s in e['lexical_evidence']}
    assert sources == {'thes_fr', 'freedict_fra_eng'}
    assert all('IDIOMATICITY_UNRESOLVED' in e['alternatives'] for e in matches)


def test_unknown_opposition_is_not_manufactured():
    assert not project('Le zorb et le flup.')['devices']


def test_exact_multiword_attestation_does_not_imply_idiom(monkeypatch):
    from app.semantic.lattice import expressive_structures as module
    from app.semantic.lattice.lexical_corpus import SenseDefinition
    # Contract fixture is explicitly synthetic, not represented as corpus evidence.
    sense = SenseDefinition('prendre la porte', 'fr', 'verb', 'fixture:1',
                            'fixture definition', source_id='TEST_FIXTURE')
    monkeypatch.setattr(module, 'get_senses_and_synonyms',
                        lambda key: (sense,) if key == 'prendre la porte' else ())
    r = project('Prendre la porte.')
    assert r['expressions'][0]['lexical_evidence'] == [sense.to_dict()]
    assert r['expressions'][0]['status'] == 'LEXICAL_MULTIWORD_ATTESTED'
    assert not project('Prendre la grande porte.')['expressions']
    assert not project('Prendre, la porte.')['expressions']


def test_lines_offsets_unicode_and_sound_unknown():
    text = 'La lumière\r\nLa mer\n\nLa lumière'
    r = analyze_verse_form(text)
    assert len(r['lines']) == 4
    assert r['repeated_lines'][0]['line_refs'] == ['line:1', 'line:4']
    for line in r['lines']:
        assert text[slice(*line['span'])] == line['raw']
        assert line['phonetic_syllables'] is None
        assert line['metric_counts'] == []
    assert r['rhyme_scheme'] is None and r['rhymes'] == []


def test_comparison_does_not_select_subject_over_object():
    r = project('Paul regarde Nadia comme une étoile.')
    candidates = [d for d in r['devices'] if d['kind'] == 'COMPARISON']
    assert candidates
    for d in candidates:
        assert 'compared_group_ref' not in d
        assert d['attachment_status'] == 'UNRESOLVED'
        assert d['compared_group_candidates']


def test_unicode_line_boundaries_are_not_in_line_contents():
    r = analyze_verse_form('été\u2028mer\u0085soir')
    assert [line['raw'] for line in r['lines']] == ['été', 'mer', 'soir']


def test_repetition_constraint_is_minimum():
    r = verify_composition(parse_utterance('Paul part. Paul part. Paul part.'),
                           [dict(kind='TOKEN_REPETITION', form='Paul', count=2)])
    assert r['verdict'] == 'PASS'
    assert r['checks'][0]['evidence']['token_count'] == 3


def test_native_normalization_does_not_claim_raw_repetition_count():
    frame = parse_utterance('Paul Paul Paul.')
    r = verify_composition(frame, [dict(kind='TOKEN_REPETITION', form='Paul', count=2)])
    assert r['verdict'] == 'FAIL'
    assert r['checks'][0]['evidence']['token_count'] == 1
    assert project_expressive_structures(frame)['coverage']['token_repetition'] == 'NATIVE_TOKENS_ONLY_NOT_RAW_TEXT_COUNT'


@pytest.mark.parametrize('text', ['Les poules du couvent\nLes hommes couvent',
                               'nation\npassion', '', 'été\nété'])
def test_graphic_endings_never_prove_rhyme_or_syllables(text):
    r = analyze_verse_form(text)
    assert r['phonetic_status'] == r['meter_status'] == 'UNRESOLVED'
    assert r['rhymes'] == [] and r['rhyme_scheme'] is None
    assert r['alliterations'] == r['assonances'] == []


def test_composition_independent_of_literary_appearance():
    frame = parse_utterance('Paul part.\nPaul part.')
    constraints = [dict(kind='LINE_COUNT', count=2),
                   dict(kind='TOKEN_REPETITION', form='Paul', count=2)]
    assert verify_composition(frame, constraints)['verdict'] == 'PASS'
    assert verify_composition(frame, [dict(kind='LINE_COUNT', count=3)])['verdict'] == 'FAIL'
    for kind in ['METER', 'RHYME_SCHEME', 'METAPHOR', 'COMPARISON',
                 'PRESERVE_GRAMMAR', 'UNRECOGNIZED']:
        result = verify_composition(frame, constraints + [dict(kind=kind)])
        assert result['verdict'] == 'UNKNOWN'
        assert not result['generation_performed']
    assert verify_composition(frame, [])['verdict'] == 'UNKNOWN'


@pytest.mark.parametrize('constraint', [dict(kind='LINE_COUNT', count=True),
    dict(kind='LINE_COUNT', count=-1), dict(kind='TOKEN_REPETITION', form='', count=2)])
def test_invalid_constraints_rejected(constraint):
    with pytest.raises(ValueError):
        verify_composition(parse_utterance('Paul part.'), [constraint])
