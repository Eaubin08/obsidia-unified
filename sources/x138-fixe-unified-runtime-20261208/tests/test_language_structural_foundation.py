"""Structural language contracts: syntax is neither meaning nor an authority."""
from dataclasses import asdict
import json

import pytest

from app.semantic.lattice.french_grammar import parse_utterance


def structure(text):
    frame = parse_utterance(text)
    result = frame.structural_analysis
    assert result['schema'] == 'BRODY_STRUCTURAL_LANGUAGE_V0'
    assert result['original'] == text
    assert result['boundary']['decision_authority'] == 'KX108_ONLY'
    assert result['boundary']['memory_write'] is False
    assert result['boundary']['verified_fact'] is False
    assert result['boundary']['execution_authorized'] is False
    return frame, result


def token(s, raw):
    matches = [t for t in s['tokens'] if t['raw'].casefold() == raw.casefold()]
    assert len(matches) == 1, (raw, matches)
    return matches[0]


def groups(s, kind=None, function=None):
    return [g for g in s['groups'] if (kind is None or g['kind'] == kind)
            and (function is None or g['function'] == function)]


@pytest.mark.parametrize('text', [
    'Le daxon transporte une nérule.',
    'Une nérule transporte le daxon.',
    'Les daxons transportent des nérules.',
])
def test_unknown_nominal_slots_keep_structure_without_meaning(text):
    frame, s = structure(text)
    assert len(groups(s, function='SUBJECT')) == 1
    assert len(groups(s, function='DIRECT_OBJECT')) == 1
    unknown = [t for t in s['tokens'] if t['normalized'] in {'daxon', 'daxons', 'nérule', 'nérules'}]
    assert len(unknown) == 2
    assert all(t['lexical_status'] == 'UNATTESTED' and t['selected_nature'] == 'UNKNOWN' for t in unknown)
    assert all(any(t['id'] in g['token_refs'] for g in groups(s, kind='NP')) for t in unknown)
    assert all(t['semantic_status'] == 'UNKNOWN' for t in unknown)
    assert s['provenance']['parser'] == 'builtin_french_grammar_v0'


@pytest.mark.parametrize('text', [
    'Les clients comprennent mieux les réponses.',
    'Le robot fait une réponse.',
    'Le système maintient la pression.',
])
def test_nature_and_function_are_separate(text):
    _, s = structure(text)
    subjects = groups(s, function='SUBJECT')
    objects = groups(s, function='DIRECT_OBJECT')
    assert subjects and objects
    subject_tokens = [t for t in s['tokens'] if t['id'] in subjects[0]['token_refs']]
    assert any('SUBJECT' in t['functions'] for t in subject_tokens)
    assert all(t['selected_nature'] != 'SUBJECT' for t in s['tokens'])
    assert any(t['selected_nature'] == 'VERB' for t in s['tokens'])


def test_hierarchy_spans_and_dependencies_are_source_aligned():
    text = 'Le petit robot prépare rapidement une réponse claire.'
    _, s = structure(text)
    by_id = {g['id']: g for g in s['groups']}
    assert len(by_id) == len(s['groups'])
    for t in s['tokens']:
        assert text[slice(*t['span'])] == t['raw']
    for g in s['groups']:
        assert text[slice(*g['span'])] == g['raw']
        if g['parent'] is not None:
            p = by_id[g['parent']]
            assert p['span'][0] <= g['span'][0] <= g['span'][1] <= p['span'][1]
            assert g['id'] in p['children']
    assert groups(s, kind='CLAUSE') and groups(s, kind='VP') and groups(s, kind='NP')
    assert groups(s, kind='ADJP') and groups(s, kind='ADVP')
    assert {'SUBJECT', 'DIRECT_OBJECT', 'MODIFIER'} <= {d['relation'] for d in s['dependencies']}


def test_adjective_and_adverb_modify_different_hosts():
    _, s = structure('Le petit robot prépare rapidement une réponse claire.')
    assert token(s, 'petit')['selected_nature'] == 'ADJECTIVE'
    assert token(s, 'claire')['selected_nature'] == 'ADJECTIVE'
    assert token(s, 'rapidement')['selected_nature'] == 'ADVERB'
    mods = [g for g in groups(s, function='MODIFIER')]
    assert {g['kind'] for g in mods} >= {'ADJP', 'ADVP'}


@pytest.mark.parametrize('text', ['Prépare une réponse claire.', 'Préparez une réponse claire.'])
def test_imperative_does_not_invent_written_subject(text):
    frame, s = structure(text)
    assert not groups(s, function='SUBJECT')
    assert any(x['kind'] == 'IMPLICIT_SUBJECT' for x in s['unresolved'])
    assert any(u.verb_form == 'IMPERATIVE' for u in frame.units)


def test_inversion_preserves_real_subject_token():
    _, s = structure('Comprennent-ils les réponses ?')
    subject = groups(s, function='SUBJECT')
    assert len(subject) == 1 and subject[0]['raw'].casefold() == 'ils'
    assert token(s, 'ils')['selected_nature'] == 'PRONOUN'


def test_subordinate_keeps_distinct_subject_and_host():
    frame, s = structure('Je veux que les clients comprennent les réponses.')
    assert len(groups(s, kind='CLAUSE')) >= 2
    assert len(groups(s, function='SUBJECT')) >= 2
    assert any(r['kind'] in {'WANTS', 'EMBEDS'} for r in s['clause_relations'])
    assert any(u.embedded_under is not None for u in frame.units)
    by_id = {g['id']: g for g in s['groups']}
    assert any(by_id[g['parent']]['kind'] == 'CLAUSE' for g in groups(s, kind='CLAUSE'))


def test_lexical_alternatives_retained_even_when_nominal_role_selected():
    _, s = structure('Paul fait confiance à Marie.')
    t = token(s, 'confiance')
    assert {'NOUN', 'VERB'} <= set(t['nature_candidates'])
    assert t['selected_nature'] == 'NOUN'
    assert t['nature_analyses']
    assert any(a['source_id'] == 'morphalou_3_1' for a in t['nature_analyses'])
    assert s['alternatives']


def test_no_lexical_semantic_or_entity_truth_promotion():
    frame, s = structure('Paul fait confiance à Marie.')
    assert not frame.closure
    assert s['semantic_status'] == 'NOT_EVALUATED'
    assert all(t['semantic_status'] == 'UNKNOWN' for t in s['tokens'])
    assert token(s, 'Marie')['semantic_status'] == 'UNKNOWN'
    assert all(not a.get('verified_fact', False) for t in s['tokens'] for a in t['nature_analyses'])


def test_unresolved_pronoun_is_not_grammatical_failure_or_fake_binding():
    frame, s = structure('Paul le transporte.')
    assert groups(s, function='DIRECT_OBJECT')
    assert token(s, 'le')['selected_nature'] == 'PRONOUN'
    assert frame.unresolved_references
    assert s['references'] == list(frame.unresolved_references)
    assert not frame.closure


def test_unknown_predicate_is_not_synthesized():
    frame, s = structure('Le daxon florbule une nérule.')
    assert not frame.closure
    assert not any(g['function'] == 'VERBAL_PREDICATE' for g in s['groups'])
    assert any(x['kind'] == 'UNANALYZED_CONTENT' for x in s['unresolved'])
    assert token(s, 'florbule')['selected_nature'] == 'UNKNOWN'


def test_agreement_is_evidence_bounded_not_an_observation():
    _, s = structure('Les petits robots transportent les réponses claires.')
    assert s['agreements']
    assert any(x['kind'] == 'SUBJECT_VERB' for x in s['agreements'])
    assert all(x['status'] in {'COMPATIBLE', 'INCOMPATIBLE', 'UNKNOWN'} for x in s['agreements'])
    assert all(x['verified_fact'] is False for x in s['agreements'])


def test_corpus_loss_keeps_unknowns_and_source_not_fake_attestation(monkeypatch):
    from app.semantic.lattice import lexical_corpus
    monkeypatch.setattr(lexical_corpus, 'lookup_surface_form', lambda *a, **k: ())
    _, s = structure('Paul prépare une nérule.')
    t = token(s, 'nérule')
    assert t['selected_nature'] == 'UNKNOWN' and t['lexical_status'] == 'UNATTESTED'
    assert not t['nature_analyses']


def test_oblique_hierarchy_keeps_unresolved_role():
    frame, s = structure('Paul transporte la réponse sur le serveur.')
    pp = groups(s, kind='PP')
    assert pp and any(g['function'] == 'OBLIQUE' for g in pp)
    assert any(g['status'] == 'UNRESOLVED' for g in pp)
    assert not frame.closure


@pytest.mark.parametrize('text', ['Il ne faut pas que cela arrive.', 'Je veux que Paul ne parte pas.'])
def test_scope_and_negation_remain_owned_by_existing_units(text):
    frame, s = structure(text)
    assert s['clause_relations'] == [dict(kind=r.kind, source=r.source, target=r.target,
                                           evidence=r.evidence) for r in frame.relations]
    assert s['scopes'] == [dict(unit=u.id, clause=u.clause, embedded_under=u.embedded_under,
                               polarity=u.polarity, modality=u.modality, negator=u.negator)
                          for u in frame.units]


def test_original_and_serialization_and_readonly_boundary():
    text = 'Euh, faut pas que sa fasse robot.'
    frame, s = structure(text)
    assert s['original'] == frame.raw == text
    assert json.loads(json.dumps(asdict(frame), ensure_ascii=False))['structural_analysis'] == s
    assert s['provenance']['source_sha256']
    assert s['boundary']['memory_write'] is False and not frame.boundary['emits_act']


def test_clitic_finite_contrast_not_erased():
    _, s = structure('Je la lance.')
    assert token(s, 'lance')['selected_nature'] == 'VERB'
    assert token(s, 'la')['selected_nature'] == 'PRONOUN'
    assert groups(s, function='DIRECT_OBJECT')


@pytest.mark.parametrize('text, adjective', [
    ('Le robot prépare une réponse claire.', 'claire'),
    ('Le système prépare une explication précise.', 'précise'),
    ('Les robots préparent des réponses claires.', 'claires'),
])
def test_postnominal_adjective_not_second_finite_predicate(text, adjective):
    frame, s = structure(text)
    assert len(frame.units) == 1
    assert token(s, adjective)['selected_nature'] == 'ADJECTIVE'
    assert 'DIRECT_OBJECT' in token(s, adjective)['functions']


@pytest.mark.parametrize('text, verb', [('Paul ferme la porte.', 'ferme'),
                                       ('La porte ferme.', 'ferme'),
                                       ('Paul claire le propos.', 'claire')])
def test_postnominal_rule_never_erases_actual_independent_finite(text, verb):
    frame, s = structure(text)
    assert any(u.surface == verb for u in frame.units)
    assert token(s, verb)['selected_nature'] == 'VERB'


def test_unassigned_np_and_pronoun_are_preserved_without_licensing_a_role():
    _, s = structure('Je parle du ton. Elle est claire.')
    assert any(g['kind'] == 'NP' and 'ton' in g['head'] for g in s['groups'])
    assert token(s, 'Elle')['selected_nature'] == 'PRONOUN'
    assert token(s, 'Elle')['semantic_status'] == 'UNKNOWN'

@pytest.mark.parametrize('text, head', [
    ('Paul analyse la qualité des réponses.', 'qualité'),
    ('Paul prépare une réponse du client.', 'réponse'),
])
def test_nominal_complement_keeps_parent_head_and_child_hierarchy(text, head):
    _, s = structure(text)
    obj = groups(s, function='DIRECT_OBJECT')[0]
    assert obj['head'] == head
    by_id = {g['id']: g for g in s['groups']}
    pp = [by_id[x] for x in obj['children'] if by_id[x]['kind'] == 'PP']
    assert pp and pp[0]['function'] == 'NOMINAL_COMPLEMENT'
    assert pp[0]['children']


def test_definite_subject_homograph_not_false_imperative():
    frame, s = structure('La demande concerne la réponse.')
    assert [u.lemma for u in frame.units] == ['concerner']
    assert token(s, 'demande')['selected_nature'] == 'NOUN'
    assert groups(s, function='SUBJECT')[0]['head'] == 'demande'


@pytest.mark.parametrize('text, head', [
    ('Je parle de la réponse, pas du client.', 'client'),
    ('Je parle de la porte, pas du responsable.', 'responsable'),
])
def test_constituent_negation_does_not_make_pas_a_nominal_head(text, head):
    _, s = structure(text)
    assert token(s, 'pas')['selected_nature'] == 'ADVERB'
    assert all(g['head'] != 'pas' for g in groups(s, kind='NP'))
    assert any(g['head'] == head for g in groups(s, kind='NP'))
    assert any(d['relation'] == 'CONSTITUENT_NEGATION' for d in s['dependencies'])


@pytest.mark.parametrize('text', ['Les robot préparent une réponse.', 'Le robots prépare une réponse.'])
def test_determiner_noun_disagreement_not_hidden_by_verb_agreement(text):
    _, s = structure(text)
    assert any(a['kind']=='DETERMINER_NOUN' and a['status']=='INCOMPATIBLE' for a in s['agreements'])
    assert s['status'] == 'PARTIAL'

def test_implemented_rule_definitions_are_resolvable_and_non_authoritative():
    _, s = structure('Le petit robot prépare rapidement une réponse claire.')
    rules={r['id']:r for r in s['rule_definitions']}
    assert rules
    for d in s['dependencies']:
        assert d['source_rule'] in rules
    for g in s['groups']:
        assert g['source_rule'] in rules
    for r in rules.values():
        assert r['input'] and r['output'] and r['conditions'] and r['implementation']
        assert r['authority_created'] is False and r['semantic_truth_created'] is False

@pytest.mark.parametrize('text, expected, raw', [
    ('Je parle de la réponse.', 'réponse', 'de la réponse'),
    ('Je parle de mon client.', 'client', 'de mon client'),
])
def test_preposition_and_article_preserve_nominal_head(text, expected, raw):
    _, s = structure(text)
    matching=[g for g in groups(s, kind='NP') if g['raw'].casefold()==raw]
    assert matching and matching[0]['head']==expected
    assert matching[0]['head_token_ref'] == token(s, expected)['id']


def test_closed_homograph_used_as_nominal_after_article_without_extra_head():
    _, s=structure('Paul transporte le la.')
    assert token(s,'la')['selected_nature']=='NOUN'
    assert groups(s,function='DIRECT_OBJECT')[0]['head']=='la'


def test_multi_noun_head_not_arbitrarily_replaced_by_last_word():
    _, s=structure('Paul améliore le service client.')
    obj=groups(s,function='DIRECT_OBJECT')[0]
    assert obj['source_argument_head']=='service client'
    assert obj['head']=='service client' and obj['head_token_ref'] is None

@pytest.mark.parametrize('text, lemma, subject', [
    ('La petite machine prépare lentement un document lisible.', 'préparer', 'petite machine'),
    ('Les petites machines préparent une réponse.', 'préparer', 'petites machines'),
    ('Le grand programme contrôle une réponse.', 'contrôler', 'grand programme'),
    ('Une petite machine prépare une réponse.', 'préparer', 'petite machine'),
    ('Cette petite machine prépare une réponse.', 'préparer', 'petite machine'),
])
def test_qualified_nominal_subject_not_finite_homograph(text, lemma, subject):
    frame, s=structure(text)
    assert len(frame.units)==1 and frame.units[0].lemma==lemma
    assert frame.units[0].subject==subject
    sg=groups(s,function='SUBJECT')[0]
    assert sg['head'] in {'machine','machines','programme'}
    assert any(g['kind']=='ADJP' and g['parent']==sg['id'] for g in s['groups'])


@pytest.mark.parametrize('text, lemma', [
    ('La petite demande une réponse.', 'demander'),
    ('La petite machine un projet.', 'machiner'),
    ('Le grand programme une réponse.', 'programmer'),
])
def test_qualified_subject_without_second_finite_preserves_actual_verb(text, lemma):
    frame, s=structure(text)
    assert any(u.lemma==lemma for u in frame.units)
    assert any(t['selected_nature']=='VERB' and any(a['lemma']==lemma for a in t['nature_analyses'])
               for t in s['tokens'])


def test_unattested_qualifier_does_not_provide_false_nominal_license():
    frame, s=structure('La florvaxe machine prépare une réponse.')
    assert token(s,'florvaxe')['lexical_status']=='UNATTESTED'
    assert not any(flag.startswith('corpus_definite_subject_nominal:machine') for flag in frame.orthography_flags)

@pytest.mark.parametrize('text, modality', [
    ('Explique comment le seuil peut modifier le résultat.', 'ABILITY_OR_PERMISSION'),
    ('Explique pourquoi le robot doit préparer une réponse.', 'OBLIGATION'),
    ('Paul explique comment la personne veut préparer une réponse.', 'DESIRE'),
    ('Paul explique que le robot peut préparer une réponse.', 'ABILITY_OR_PERMISSION'),
])
def test_postnominal_adjective_rule_respects_complement_scope_and_modal_chain(text, modality):
    frame, s=structure(text)
    assert any(u.modality==modality for u in frame.units)
    assert not any(flag in {'corpus_object_adjective:peut', 'corpus_object_adjective:doit',
                            'corpus_object_adjective:veut'} for flag in frame.orthography_flags)
    assert not any('peut' in (g['head'] or '').split() and g['function']=='SUBJECT' for g in s['groups'])


def test_licensed_modal_infinitive_not_adjective_even_without_complement_marker():
    frame, _=structure('Paul décrit le robot peut préparer une réponse.')
    assert any(u.modality=='ABILITY_OR_PERMISSION' for u in frame.units)
    assert 'corpus_object_adjective:peut' not in frame.orthography_flags


def test_true_object_adjective_still_licensed_with_no_embedded_modal():
    frame, s=structure('Paul prépare une réponse claire.')
    assert 'corpus_object_adjective:claire' in frame.orthography_flags
    assert token(s,'claire')['selected_nature']=='ADJECTIVE'