"""P6-I tests: source-backed cases use the local verified FreeDict TEI; fixtures are named."""
from copy import deepcopy
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from app.semantic.lattice.french_grammar import parse_utterance
from app.semantic.lattice.freedict_phonetics import (
    PINNED_SHA256, extract_freedict_pronunciations,
    lookup_freedict_lexical_forms, lookup_freedict_pronunciations,
)
from app.semantic.lattice.lexical_grounding import (
    analyze_text_with_lexical_grounding, ground_p1_tokens,
)
from app.semantic.lattice.french_versification import (
    build_freedict_word_binding, build_french_versification_evidence,
)
from app.semantic.lattice.freedict_phonetics import decode_freedict_pronunciation
from app.semantic.lattice.communication import digest


ROOT = Path(__file__).resolve().parents[1]
TEI = ROOT / 'docs/evidence/p6_e_local_20261105/source/freedict_fra_eng.tei'
MANIFEST = ROOT / 'data/linguistic_corpus/DOWNLOAD_MANIFEST.json'


@pytest.fixture(scope='module')
def extraction():
    source = next(row for row in json.loads(MANIFEST.read_text(encoding='utf-8'))
                  if row['id'] == 'freedict_fra_eng')
    return extract_freedict_pronunciations(TEI, source)


def _tokens(frame):
    return [row for row in frame.structural_analysis['tokens']
            if row.get('selected_nature') != 'PUNCTUATION']


def _synthetic_extraction(base, forms):
    """Fixture-only source rows; never represented as records from real TEI."""
    fixture = deepcopy(base)
    fixture['records'] = []
    fixture['lexical_forms'] = []
    for i, row in enumerate(forms, 1):
        lemma = row['lemma']
        entry_ref = f'fixture:entry:{i}'
        form_ref = f'{entry_ref}/form:1'
        refs = []
        form = dict(lemma_candidates=list(row.get('lemma_candidates', [lemma])),
            language='fr', source_id='freedict_fra_eng', source_version='0.4.1',
            source_date='2018-08-11', source_sha256=PINNED_SHA256,
            source_url=fixture['source']['url'], license='GPL v2+',
            entry_ref=entry_ref, entry_position=i, form_ref=form_ref,
            sense_refs=[f'{entry_ref}/sense:1'], pronunciation_variant_refs=refs,
            pronunciation_status='PHONETIC_UNRESOLVED',
            verification_status='SYNTHETIC_FIXTURE_NOT_SOURCE_DATA')
        fixture['lexical_forms'].append(form)
        pronunciations = row.get('pronunciations',
            [row['pronunciation']] if 'pronunciation' in row else [])
        for pron_index, pronunciation in enumerate(pronunciations, 1):
            variant_ref = f'{form_ref}/pron:{pron_index}'
            refs.append(variant_ref)
            form['pronunciation_status'] = 'SOURCE_PRONUNCIATIONS_AVAILABLE'
            fixture['records'].append(dict(lemma=lemma if len(form['lemma_candidates']) == 1 else None,
                lemma_candidates=list(form['lemma_candidates']), language='fr',
                pronunciation=pronunciation, raw_pronunciation=pronunciation,
                notation=None, notation_status='NOT_DECLARED_IN_SOURCE',
                source_id='freedict_fra_eng', source_version='0.4.1', source_date='2018-08-11',
                source_sha256=PINNED_SHA256, source_url=fixture['source']['url'],
                license='GPL v2+', entry_ref=entry_ref, entry_position=i, form_ref=form_ref,
                variant_ref=variant_ref, sense_refs=[f'{entry_ref}/sense:1'], confidence=None,
                verification_status='SOURCE_SHA256_VERIFIED_NOTATION_UNVALIDATED'))
    return fixture


def test_real_exact_surface_match_preserves_free_dict_entries_and_variants(extraction):
    frame = parse_utterance('Adonis')
    result = ground_p1_tokens(frame, extraction)
    token = result['tokens'][0]
    matches = [candidate for candidate in token['lexical_candidates']
               if 'EXACT_SURFACE_MATCH' in candidate['match_methods']]
    assert matches
    assert all(candidate['source_form']['source_sha256'] == PINNED_SHA256 for candidate in matches)
    for candidate in matches:
        assert candidate['pronunciation_variant_refs'] == [
            row['variant_ref'] for row in lookup_freedict_pronunciations(
                extraction, candidate['lemma_candidate'])
            if row['entry_ref'] == candidate['source_form']['entry_ref']
            and row['form_ref'] == candidate['source_form']['form_ref']]
    assert result['coverage']['verified_lemma_matches'] == 0


def test_real_p1_morphological_candidates_are_not_promoted_to_verified_lemmas(extraction):
    token = ground_p1_tokens(parse_utterance('aime'), extraction)['tokens'][0]
    p1_rows = token['p1_morphological_evidence']
    assert p1_rows
    assert all(row['status'] == 'MORPHOLOGICAL_CANDIDATE_NOT_VERIFIED_LEMMA'
               for row in p1_rows)
    assert any(candidate['match_method'] == 'MORPHOLOGICAL_ALTERNATIVE'
               for candidate in token['lexical_candidates'])
    assert token['binding_status'] in {'AMBIGUOUS_BINDING', 'MORPHOLOGICAL_ALTERNATIVE',
                                       'EXACT_SURFACE_MATCH'}


def test_real_source_forms_without_pronunciation_are_lookupable_and_unresolved(extraction):
    form = next(row for row in extraction['lexical_forms']
                if len(row['lemma_candidates']) == 1 and
                not row['pronunciation_variant_refs'] and
                row['lemma_candidates'][0].isalpha() and
                2 <= len(row['lemma_candidates'][0]) <= 18)
    lemma = form['lemma_candidates'][0]
    assert any(row['entry_ref'] == form['entry_ref'] and row['form_ref'] == form['form_ref']
               for row in lookup_freedict_lexical_forms(extraction, lemma))
    assert not any(row['entry_ref'] == form['entry_ref'] and row['form_ref'] == form['form_ref']
                   for row in lookup_freedict_pronunciations(extraction, lemma))
    frame = parse_utterance(lemma)
    grounded = ground_p1_tokens(frame, extraction)['tokens']
    matches = [candidate for candidate in grounded[0]['lexical_candidates']
               if candidate['source_form']['entry_ref'] == form['entry_ref']
               and candidate['source_form']['form_ref'] == form['form_ref']]
    assert matches
    assert all(candidate['pronunciation_status'] == 'PHONETIC_UNRESOLVED'
               for candidate in matches)
    pipeline = analyze_text_with_lexical_grounding(lemma, extraction)
    assert grounded[0]['token_ref'] in pipeline['p6h']['skipped_token_refs']
    assert pipeline['p6h']['h1']['lines'][0]['status'] == 'METRIC_UNRESOLVED'


def test_fixture_ambiguous_surface_entries_keep_each_identity_and_variant(extraction):
    fixture = _synthetic_extraction(extraction, [
        {'lemma': 'chat', 'pronunciation': 'ʃa'},
        {'lemma': 'chat', 'pronunciation': 'ʃa'},
    ])
    token = ground_p1_tokens(parse_utterance('chat'), fixture)['tokens'][0]
    assert token['binding_status'] == 'AMBIGUOUS_BINDING'
    assert len(token['lexical_candidates']) == 2
    assert len({row['source_form']['entry_ref'] for row in token['lexical_candidates']}) == 2
    assert len({row['pronunciation_variant_refs'][0] for row in token['lexical_candidates']}) == 2


def test_fixture_p1_normalized_form_is_not_mislabeled_exact_surface(extraction):
    fixture = _synthetic_extraction(extraction, [
        {'lemma': 'chat', 'pronunciation': 'ʃa'},
        {'lemma': 'chats', 'pronunciation': 'ʃa'},
    ])
    frame = parse_utterance('chat')
    structure = deepcopy(frame.structural_analysis)
    structure['tokens'][0]['normalized'] = 'chats'  # Synthetic P1 normalization candidate.
    normalized_frame = SimpleNamespace(raw=frame.raw, structural_analysis=structure)
    token = ground_p1_tokens(normalized_frame, fixture)['tokens'][0]
    methods = {row['lemma_candidate']: row['match_methods']
               for row in token['lexical_candidates']}
    assert 'EXACT_SURFACE_MATCH' in methods['chat']
    assert 'NORMALIZED_FORM_CANDIDATE' not in methods['chat']
    assert methods['chats'] == ['NORMALIZED_FORM_CANDIDATE']


def test_fixture_h_rejects_match_method_not_supported_by_the_p1_token(extraction):
    fixture = _synthetic_extraction(extraction, [
        {'lemma': 'chats', 'pronunciation': 'ʃa'},
    ])
    frame = parse_utterance('chat')
    token = _tokens(frame)[0]
    record = lookup_freedict_pronunciations(fixture, 'chats')[0]
    decoded = decode_freedict_pronunciation(record)
    evidence = dict(schema='BRODY_P6_I_TOKEN_ENTRY_BINDING_V1',
        token_ref=token['id'], text_span=token['span'], surface_form=token['raw'],
        lemma_candidate='chats', match_method='EXACT_SURFACE_MATCH',
        match_methods=['EXACT_SURFACE_MATCH'], binding_status='EXACT_SURFACE_MATCH',
        source_id='freedict_fra_eng', source_version='0.4.1',
        source_sha256=PINNED_SHA256, entry_ref=record['entry_ref'],
        form_ref=record['form_ref'], variant_ref=record['variant_ref'],
        p1_structure_sha256=digest(frame.structural_analysis))
    binding = build_freedict_word_binding(token['id'], 'chats', decoded,
        lexical_grounding_evidence=evidence)
    with pytest.raises(ValueError, match='P6_H_AUTOMATIC_GROUNDING_EVIDENCE_INVALID'):
        build_french_versification_evidence(frame, [binding])


def test_fixture_unresolved_surface_is_not_approximated(extraction):
    token = ground_p1_tokens(parse_utterance('qxqzxv'), extraction)['tokens'][0]
    assert token['binding_status'] == 'UNRESOLVED_BINDING'
    assert token['lexical_candidates'] == []
    pipeline = analyze_text_with_lexical_grounding('qxqzxv', extraction)
    assert pipeline['p6h']['h1']['lines'][0]['status'] == 'METRIC_UNRESOLVED'
    assert pipeline['p6h3']['result']['verse']['french_versification_status']['rhyme'] == 'RHYME_UNRESOLVED'


def test_fixture_multi_lemma_form_does_not_cross_pair_its_pronunciation(extraction):
    fixture = _synthetic_extraction(extraction, [
        {'lemma': 'chat', 'lemma_candidates': ['chat', 'chats'], 'pronunciation': 'ʃa'},
    ])
    token = ground_p1_tokens(parse_utterance('chat'), fixture)['tokens'][0]
    assert token['binding_status'] == 'AMBIGUOUS_BINDING'
    assert token['lexical_candidates'][0]['pronunciation_status'] == \
        'PRONUNCIATION_LEMMA_PAIRING_UNRESOLVED'
    assert token['lexical_candidates'][0]['pronunciation_records'] == []


def test_fixture_pronunciation_variants_are_all_preserved(extraction):
    fixture = _synthetic_extraction(extraction, [
        {'lemma': 'chat', 'pronunciations': ['ʃa', 'ʃaː']},
    ])
    result = analyze_text_with_lexical_grounding('chat', fixture)
    candidate = result['lexical_grounding']['tokens'][0]['lexical_candidates'][0]
    assert len(candidate['pronunciation_variant_refs']) == 2
    assert len(result['p6g']['candidates']) == 2


def test_fixture_pronounced_branch_does_not_hide_unpronounced_lexical_alternative(extraction):
    fixture = _synthetic_extraction(extraction, [
        {'lemma': 'chat', 'pronunciation': 'ʃa'},
        {'lemma': 'chat'},
    ])
    result = analyze_text_with_lexical_grounding('chat', fixture)
    token = result['lexical_grounding']['tokens'][0]
    assert token['binding_status'] == 'AMBIGUOUS_BINDING'
    assert token['h_binding_coverage'] == 'INCOMPLETE_PRONUNCIATION_BRANCH'
    assert result['p6g']['candidates']
    assert result['p6h']['binding_count'] == 0
    assert token['token_ref'] in result['p6h']['skipped_token_refs']
    assert result['p6h']['h1']['lines'][0]['status'] == 'METRIC_UNRESOLVED'


def test_end_to_end_real_free_dict_runs_p1_through_h3_without_mutation(extraction):
    text = 'Adonis\nami'
    frame = parse_utterance(text)
    before = json.dumps(frame.structural_analysis, sort_keys=True, ensure_ascii=False)
    result = analyze_text_with_lexical_grounding(text, extraction)
    assert result['text'] == text
    assert result['p1']['structure_sha256'] == result['lexical_grounding']['p1_structure_sha256']
    assert result['p6e']['source']['source_sha256'] == PINNED_SHA256
    assert result['p6f']['decoded_pronunciations'] > 0
    assert result['p6g']['candidates']
    assert result['p6h']['binding_count'] > 0
    assert result['p6h3']['result']['original_expression'] == text
    assert 'french_versification_status' in result['p6h3']['result']['verse']
    assert json.dumps(frame.structural_analysis, sort_keys=True, ensure_ascii=False) == before
    assert result['uncertainty']


def test_auto_binding_and_manual_binding_paths_both_remain_supported(extraction):
    text = 'Adonis'
    result = analyze_text_with_lexical_grounding(text, extraction)
    frame = parse_utterance(text)
    candidate = next(row for row in result['p6g']['candidates']
                     if row['surface_form'] == 'Adonis')
    decoded = candidate['decoded']
    manual = build_freedict_word_binding(_tokens(frame)[0]['id'],
        candidate['lemma_candidate'], decoded)
    manual_packet = build_french_versification_evidence(frame, [manual])
    assert manual['binding_status'] == 'MANUALLY_DECLARED_TOKEN_TO_LEMMA'
    assert manual_packet['meter']['lines'][0]['count_candidates'] == \
        result['p6h']['h1']['lines'][0]['count_candidates']
    assert any(row['binding_status'] == 'AUTOMATIC_P6_I_CANDIDATE'
               for row in result['p6h3']['result']['verse']['lines'][0]
                   .get('french_metric_evidence', {}).get('source_refs', []))


def test_adversarial_source_hash_span_variant_and_bounds_are_rejected(extraction):
    bad_source = deepcopy(extraction)
    bad_source['source']['sha256_observed'] = '0' * 64
    with pytest.raises(ValueError, match='P6_I_EXTRACTION_SOURCE_MISMATCH'):
        ground_p1_tokens(parse_utterance('Adonis'), bad_source)

    bad_variant = deepcopy(extraction)
    bad_variant['lexical_forms'][0]['pronunciation_variant_refs'].append('fixture:unknown')
    with pytest.raises(ValueError, match='P6_I_FORM_VARIANT_INDEX_MISMATCH'):
        ground_p1_tokens(parse_utterance('Adonis'), bad_variant)

    bad_record = deepcopy(extraction)
    bad_record['records'][0]['source_sha256'] = '0' * 64
    with pytest.raises(ValueError, match='P6_I_PRONUNCIATION_PROVENANCE_MISMATCH'):
        ground_p1_tokens(parse_utterance('Adonis'), bad_record)

    frame = parse_utterance('Adonis')
    structure = deepcopy(frame.structural_analysis)
    structure['tokens'][0]['span'] = [0, len(frame.raw) + 1]
    malformed = SimpleNamespace(raw=frame.raw, structural_analysis=structure)
    with pytest.raises(ValueError, match='P6_I_P1_TOKEN_SPAN_INVALID'):
        ground_p1_tokens(malformed, extraction)

    with pytest.raises(ValueError, match='P6_I_TEXT_LIMIT_OR_TYPE_INVALID'):
        analyze_text_with_lexical_grounding('a' * 20001, extraction)


def test_fixture_manual_binding_rejects_forged_automatic_provenance(extraction):
    result = analyze_text_with_lexical_grounding('Adonis', extraction)
    source_ids = (result['p6h3']['result']['verse']['french_versification_provenance']
                  ['sources']['source_ids'])
    assert source_ids == ['freedict_fra_eng']
    actual_candidate = next(row for row in result['p6g']['candidates']
                            if row['surface_form'] == 'Adonis')
    decoded = actual_candidate['decoded']
    evidence = dict(schema='BRODY_P6_I_TOKEN_ENTRY_BINDING_V1',
        token_ref='fake-token', text_span=[0, 6], surface_form='Adonis',
        lemma_candidate=actual_candidate['lemma_candidate'], match_method='EXACT_SURFACE_MATCH',
        source_id='freedict_fra_eng', source_sha256=PINNED_SHA256,
        entry_ref=decoded['provenance']['entry_ref'], form_ref=decoded['provenance']['form_ref'],
        variant_ref=decoded['provenance']['variant_ref'])
    with pytest.raises(ValueError, match='P6_H_AUTOMATIC_GROUNDING_EVIDENCE_INVALID'):
        build_freedict_word_binding('t1', actual_candidate['lemma_candidate'], decoded,
                                    lexical_grounding_evidence=evidence)
    evidence.update(match_method='VERIFIED_LEMMA_MATCH',
                    match_methods=['VERIFIED_LEMMA_MATCH'])
    with pytest.raises(ValueError, match='P6_H_AUTOMATIC_GROUNDING_EVIDENCE_INVALID'):
        build_freedict_word_binding(_tokens(parse_utterance('Adonis'))[0]['id'],
            actual_candidate['lemma_candidate'], decoded,
            lexical_grounding_evidence=evidence)
