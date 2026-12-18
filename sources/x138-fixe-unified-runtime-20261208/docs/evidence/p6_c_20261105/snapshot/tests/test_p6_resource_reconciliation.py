"""Real lexical data tests and explicitly synthetic phonetic-port tests."""
from copy import deepcopy
import pytest
from app.semantic.lattice.communication import digest
from app.semantic.lattice.french_grammar import parse_utterance
from app.semantic.lattice.expressive_structures import (
    analyze_verse_form, project_expressive_structures, verify_composition)
from app.semantic.lattice.verse_evidence import CONDITIONAL


def packet(text, variants=None):
    """TEST_FIXTURE only: never a production pronunciation resource."""
    syllable = dict(onset=['m'], nucleus=['ɛ'], coda=['ʁ'])
    rows = []
    for i, line in enumerate(text.splitlines()):
        if line.strip():
            rows.append(dict(line_ref='line:' + str(i+1), alternatives=[dict(
                id='v1', source_ref='fixture', context='CONNECTED_LINE_PRONUNCIATION',
                unresolved_phenomena=[], syllables=[deepcopy(syllable)])]))
    if variants is not None:
        rows[0]['alternatives'] = variants
    return dict(schema='BRODY_P6_PHONETIC_EVIDENCE_V1', text_sha256=digest(text),
        sources=[dict(id='fixture', resource_sha256='0'*64, record_ref='fixture:1',
                      language='fr', system='IPA', kind='TEST_FIXTURE')], lines=rows)


def test_missing_resource_codes_and_no_false_rhyme():
    r = analyze_verse_form('couvent\ncouvent')
    assert r['phonetic_status_code'] == 'PHONETIC_UNRESOLVED'
    assert r['rhyme_status_code'] == 'RHYME_UNRESOLVED'
    assert r['phonetic_evidence_status'] == 'RESOURCE_MISSING'
    assert r['phonetic_tail_scheme'] is None and r['rhymes'] == []


def test_conditional_syllables_and_tail_equality_not_french_rhyme():
    text = 'mer\nterre'
    p = packet(text)
    before = deepcopy(p)
    r = analyze_verse_form(text, phonetic_evidence=p)
    assert p == before
    assert r['phonetic_evidence_status'] == 'SUPPLIED_NOT_AUTHENTICATED'
    assert r['phonetic_status_code'] == CONDITIONAL
    assert r['phonetic_tail_scheme'] == [0, 0]
    assert r['phonetic_tail_comparisons'][0]['equal'] is True
    assert r['rhyme_scheme'] is None and r['rhymes'] == []
    assert r['rhyme_status_code'] == 'RHYME_UNRESOLVED'
    assert all(line['phonetic_syllable_counts'] == [1] for line in r['lines'])
    assert all(line['metric_counts'] == [] for line in r['lines'])


def test_all_pronunciation_alternatives_retained():
    text = 'mer'
    p = packet(text)
    first = p['lines'][0]['alternatives'][0]
    second = deepcopy(first)
    second['id'] = 'v2'
    second['syllables'] += [dict(onset=[], nucleus=['a'], coda=[])]
    p['lines'][0]['alternatives'].append(second)
    r = analyze_verse_form(text, phonetic_evidence=p)
    assert r['lines'][0]['phonetic_syllable_counts'] == [1, 2]
    assert len(r['lines'][0]['pronunciations']) == 2
    assert r['phonetic_tail_scheme'] is None
    f = parse_utterance(text)
    c = verify_composition(f, [dict(kind='PHONETIC_SYLLABLE_COUNT', count=1)], phonetic_evidence=p)
    assert c['verdict'] == 'UNKNOWN'


@pytest.mark.parametrize('phenomenon', ['FINAL_SCHWA', 'LONG_SCHWA', 'LIAISON', 'DIAERESIS', 'SYNAERESIS'])
def test_open_context_never_proves_tail_scheme(phenomenon):
    p = packet('mer')
    alternative = p['lines'][0]['alternatives'][0]
    if phenomenon in {'FINAL_SCHWA', 'LONG_SCHWA'}:
        alternative['syllables'][-1]['nucleus'] = ['ə' if phenomenon == 'FINAL_SCHWA' else 'əː']
    else:
        alternative['unresolved_phenomena'] = [phenomenon]
    r = analyze_verse_form('mer', phonetic_evidence=p)
    assert r['phonetic_tail_scheme'] is None
    assert r['rhyme_status_code'] == 'RHYME_UNRESOLVED'


def test_missing_line_does_not_block_independent_covered_annotation():
    p = packet('mer\nterre')
    p['lines'].pop()
    r = analyze_verse_form('mer\nterre', phonetic_evidence=p)
    assert r['lines'][0]['phonetic_syllable_counts'] == [1]
    assert r['lines'][1]['pronunciations'] == []
    assert r['phonetic_status_code'] == 'PHONETIC_UNRESOLVED'
    assert r['phonetic_tail_scheme'] is None


def test_sound_constraints_are_separate_from_meter_and_french_rhyme():
    text = 'mer\nterre'
    f = parse_utterance(text)
    p = packet(text)
    good = [dict(kind='PHONETIC_SYLLABLE_COUNT', count=1),
            dict(kind='PHONETIC_TAIL_SCHEME', scheme='AA')]
    r = verify_composition(f, good, phonetic_evidence=p)
    assert r['verdict'] == 'PASS'
    assert all(c['evidence'] == CONDITIONAL for c in r['checks'])
    assert not r['phonetic_conformity_established']
    assert verify_composition(f, [dict(kind='PHONETIC_TAIL_SCHEME', scheme='AB')], phonetic_evidence=p)['verdict'] == 'FAIL'
    assert verify_composition(f, [dict(kind='PHONETIC_SYLLABLE_COUNT', count=2)], phonetic_evidence=p)['verdict'] == 'FAIL'
    for kind in ('METER', 'RHYME_SCHEME'):
        assert verify_composition(f, good + [dict(kind=kind, count=1, scheme='AA')], phonetic_evidence=p)['verdict'] == 'UNKNOWN'
    assert verify_composition(f, good)['verdict'] == 'UNKNOWN'


@pytest.mark.parametrize('fault', [
    'text_hash', 'schema', 'sources_empty', 'source_id', 'source_record', 'source_sha',
    'source_duplicate', 'system', 'language', 'empty_lines', 'line_duplicate',
    'line_invalid', 'alternatives_empty', 'variant_duplicate', 'source_ref',
    'context', 'unresolved', 'syllables_empty', 'nucleus_empty', 'phones_invalid',
    'variant_limit', 'source_kind_list', 'source_kind_none',
])
def test_malformed_evidence_fails_closed(fault):
    p = packet('mer')
    source = p['sources'][0]
    line = p['lines'][0]
    variant = line['alternatives'][0]
    if fault == 'text_hash': p['text_sha256'] = digest('another expression')
    elif fault == 'schema': p['schema'] = 'OTHER'
    elif fault == 'sources_empty': p['sources'] = []
    elif fault == 'source_id': source['id'] = ''
    elif fault == 'source_record': source['record_ref'] = ''
    elif fault == 'source_sha': source['resource_sha256'] = 'missing'
    elif fault == 'source_duplicate': p['sources'].append(deepcopy(source))
    elif fault == 'system': source['system'] = 'orthography'
    elif fault == 'language': source['language'] = 'en'
    elif fault == 'empty_lines': p['lines'] = []
    elif fault == 'line_duplicate': p['lines'].append(deepcopy(line))
    elif fault == 'line_invalid': line['line_ref'] = 'line:9'
    elif fault == 'alternatives_empty': line['alternatives'] = []
    elif fault == 'variant_duplicate': line['alternatives'].append(deepcopy(variant))
    elif fault == 'source_ref': variant['source_ref'] = 'absent'
    elif fault == 'context': variant['context'] = 'WORD_IN_ISOLATION'
    elif fault == 'unresolved': variant['unresolved_phenomena'] = None
    elif fault == 'syllables_empty': variant['syllables'] = []
    elif fault == 'nucleus_empty': variant['syllables'][0]['nucleus'] = []
    elif fault == 'phones_invalid': variant['syllables'][0]['nucleus'] = ['two words']
    elif fault == 'variant_limit': line['alternatives'] = [deepcopy(variant)] * 65
    elif fault == 'source_kind_list': source['kind'] = []
    elif fault == 'source_kind_none': source['kind'] = None
    with pytest.raises(ValueError, match='P6_INVALID_PHONETIC_EVIDENCE'):
        analyze_verse_form('mer', phonetic_evidence=p)


def test_documentary_capture_offsets_are_exact_when_source_has_spaces(monkeypatch):
    from app.semantic.lattice import expressive_structures as module
    from app.semantic.lattice.lexical_corpus import SenseDefinition
    sense = SenseDefinition('lion', 'fr', 'noun', 'TEST_FIXTURE:spacing',
        'Fig.   Un lion   , une définition synthétique.', source_id='xmlittre_fr')
    monkeypatch.setattr(module, 'get_senses_and_synonyms',
                        lambda key: (sense,) if key == 'lion' else ())
    r = project_expressive_structures(parse_utterance('Un lion.'))
    assert r['documented_usage_candidates']
    for candidate in r['documented_usage_candidates']:
        assert candidate['lexical_evidence']['definition'][slice(*candidate['definition_span'])] == 'Un lion'


def test_real_littre_usage_is_sourced_but_lion_is_not_classified():
    f = parse_utterance('Cet homme est un lion.')
    before = deepcopy(f)
    r = project_expressive_structures(f)
    assert f == before
    note = next(n for n in r['lexical_usage_notes'] if n['lexical_evidence']['lemma'] == 'lion')
    assert note['lexical_evidence']['source_id'] == 'xmlittre_fr'
    assert note['status'] == 'DOCUMENTED_LEXICAL_USAGE_NOT_TEXT_CLASSIFICATION'
    for marker in note['markers']:
        assert note['lexical_evidence']['definition'][slice(*marker['definition_span'])] == marker['raw']
    assert not r['documented_usage_candidates']
    assert not [d for d in r['devices'] if d['kind'] == 'METAPHOR']


def test_real_documented_figurative_expression_exact_match_only():
    r = project_expressive_structures(parse_utterance("Avoir un œil d'aigle."))
    candidates = r['documented_usage_candidates']
    assert candidates
    for c in candidates:
        assert c['lexical_evidence']['source_id'] == 'xmlittre_fr'
        assert c['interpretation'] == 'SOURCE_DOCUMENTED_USAGE_ONLY'
        assert 'LITERAL_CANDIDATE' in c['alternatives']
        assert r['original_expression'][slice(*c['expression_span'])].casefold() == c['lexical_evidence']['definition'][slice(*c['definition_span'])].casefold()
    assert not project_expressive_structures(parse_utterance("Avoir un petit œil d'aigle."))['documented_usage_candidates']
    assert not project_expressive_structures(parse_utterance("Paul a un œil d'aigle."))['documented_usage_candidates']


def test_supplied_phonetics_do_not_modify_native_contracts():
    from app.semantic.lattice.meaning_modifiers import project_meaning_modifiers
    f = parse_utterance('Paul peut ne pas partir.')
    before = deepcopy(f)
    p5 = project_meaning_modifiers(f)
    r = project_expressive_structures(f, phonetic_evidence=packet(f.raw))
    assert f == before and r['native_meaning'] == p5
    assert r['literal_readings'][0]['operators'] == p5['operators']
    assert not r['boundary']['execution_authorized']
