"""New P1 contract: source groups are distinct from legacy semantic heads."""
import pytest

from app.semantic.lattice.french_grammar import parse_utterance


def subjects(frame):
    return [g for g in frame.structural_analysis['groups'] if g['function'] == 'SUBJECT']


@pytest.mark.parametrize('text, whole, head', [
    ('Le grand chien noir regarde la maison.', 'Le grand chien noir', 'chien'),
    ('La petite machine prépare une réponse.', 'La petite machine', 'machine'),
    ('La réponse du client arrive.', 'La réponse du client', 'réponse'),
    ('Une vélune traverse le maridon.', 'Une vélune', 'vélune'),
    ('Le séluronqx prépare une torbuleqx.', 'Le séluronqx', 'séluronqx'),
])
def test_complete_subject_and_separate_head(text, whole, head):
    frame = parse_utterance(text)
    matches = [g for g in subjects(frame) if g['raw'] == whole]
    assert len(matches) == 1, frame.structural_analysis
    assert matches[0]['head'] == head
    assert text[slice(*matches[0]['span'])] == whole


@pytest.mark.parametrize('text', [
    'Paul et Nadia préparent le document.',
    'Le client et le responsable préparent la réponse.',
])
def test_coordinate_subject_transport_is_one_argument(text):
    frame = parse_utterance(text)
    source = [c for c in frame.coordinations if c.construction == 'coordinated_subject']
    assert source
    s = frame.structural_analysis
    matches = [g for g in subjects(frame) if g.get('coordination_ref') == source[0].id]
    assert len(matches) == 1
    assert matches[0]['span'] == list(source[0].span)
    members = [g for g in s['groups'] if g['id'] in matches[0]['member_refs']]
    assert [g['span'] for g in members] == [list(x) for x in source[0].member_spans]
    assert all(g['function'] == 'SUBJECT_MEMBER' for g in members)


@pytest.mark.parametrize('text', [
    'Elle est claire.',
    'Elle doit être plus claire.',
    'Le technicien est prudent.',
])
def test_copular_structure_is_descriptive_not_a_world_assertion(text):
    frame = parse_utterance(text)
    s = frame.structural_analysis
    constructions = [g for g in s['groups'] if g['kind'] == 'COPULAR_CONSTRUCTION']
    assert len(constructions) == 1, s
    c = constructions[0]
    assert c['semantic_resolution'] is False
    attributes = [g for g in s['groups'] if g['function'] == 'SUBJECT_ATTRIBUTE' and g['parent'] == c['id']]
    assert len(attributes) == 1
    assert attributes[0]['source_rule'] == 'existing_corpus_copular_construction'
    assert s['boundary']['verified_fact'] is False
    assert s['boundary']['memory_write'] is False
    assert s['boundary']['decision_authority'] == 'KX108_ONLY'


@pytest.mark.parametrize('text', [
    'Elle est partie.',
    'Elle doit préparer une réponse claire.',
    'Elle a préparé une réponse.',
])
def test_auxiliaries_and_non_copular_modals_not_relabelled(text):
    frame = parse_utterance(text)
    assert not any(g['kind'] == 'COPULAR_CONSTRUCTION' for g in frame.structural_analysis['groups'])


def test_unknown_nominals_do_not_acquire_meaning_from_subject_group():
    frame = parse_utterance('Une vélune traverse le maridon.')
    tokens = frame.structural_analysis['tokens']
    assert all(t['semantic_status'] == 'UNKNOWN' for t in tokens)
    assert all(t['lexical_status'] == 'UNATTESTED' for t in tokens if t['normalized'] in {'vélune', 'maridon'})
    assert not frame.structural_analysis['boundary']['semantic_resolution']


def test_inversion_and_relative_keep_native_references():
    inverted = parse_utterance('Préparez-vous le document ?')
    assert any(g['raw'].lower() == 'vous' for g in subjects(inverted))
    relative = parse_utterance('Le robot qui prépare la réponse transporte le dossier.')
    assert any(u.subject_ref is not None for u in relative.units)
    assert all(not g.get('semantic_resolution', False) for g in relative.structural_analysis['groups'])


@pytest.mark.parametrize('text, forbidden, required', [
    ('Je ne pense pas que tu lances le script.', 'TAIRE', 'EXECUTE'),
    ('Je pense que tu peux lancer le test.', 'TAIRE', 'EXECUTE'),
    ('Prépare le script puis pousse le code.', 'CODER', 'PUSH'),
    ('Le directeur a parlé au responsable.', None, 'SPEAK'),
    ('La balance est équilibrée.', 'BALANCER', None),
])
def test_corpus_homographs_selected_by_written_construction(text, forbidden, required):
    frame=parse_utterance(text)
    if forbidden:assert all(u.predicate!=forbidden for u in frame.units)
    if required:assert any(u.predicate==required for u in frame.units)
    if 'directeur' in text:
        assert any(u.subject=='directeur' for u in frame.units)
    assert frame.structural_analysis['boundary']['semantic_resolution'] is False


@pytest.mark.parametrize('text,predicate', [
    ('Je le code.', 'CODER'),
    ('Le client balance le document.', 'BALANCER'),
    ('Le client a tu son avis.', 'TAIRE'),
])
def test_real_finite_and_participle_readings_not_blanket_erased(text,predicate):
    assert any(u.predicate==predicate for u in parse_utterance(text).units)


def test_unranked_nominal_homographs_keep_head_alternatives():
    frame=parse_utterance('Le grand chien noir regarde la maison.')
    sg=[g for g in subjects(frame) if g['raw']=='Le grand chien noir'][0]
    assert 'chien' in {h['head'] for h in sg['head_candidates']}
    assert all(h['semantic_resolution'] is False for h in sg['head_candidates'])



def test_native_relative_subject_reference_transported_even_without_subject_text():
    frame=parse_utterance('La visiteuse qui prépare une lettre attend le jardinier.')
    sg=subjects(frame)
    linked=[u for u in frame.units if u.subject_ref is not None]
    assert linked
    for unit in linked:
        assert any(g['predicate_ref']==unit.id and g['span']==list(unit.subject_ref.span) for g in sg)
    resumed=[u for u in frame.units if u.predicate=='WAIT']
    assert resumed
    assert any(g['predicate_ref']==resumed[0].id and g['raw']=='La visiteuse' for g in sg)



@pytest.mark.parametrize('text', [
    'Elle doit être plus claire.',
    'Il doit être plus prudent.',
    'La réponse est claire.',
])
def test_copular_attribute_does_not_emit_homographic_action_or_close_frame(text):
    frame=parse_utterance(text)
    assert all(u.predicate not in {'PLAIRE','CLAIRER','BE_PRESENT'} for u in frame.units)
    assert frame.missing
    assert not frame.closure
    assert frame.structural_analysis['boundary']['semantic_resolution'] is False
    assert any(g['kind']=='COPULAR_CONSTRUCTION' for g in frame.structural_analysis['groups'])


def test_copular_choice_preserves_real_homographic_verb_outside_attribute_slot():
    assert any(u.predicate=='CLAIRER' for u in parse_utterance('Paul claire le propos.').units)


def test_passive_compound_remains_a_semantic_alternative_not_forced_attribute():
    frame=parse_utterance('Elle doit être lancée.')
    assert any(u.predicate=='EXECUTE' for u in frame.units)
    assert not any(g['kind']=='COPULAR_CONSTRUCTION' for g in frame.structural_analysis['groups'])



@pytest.mark.parametrize('text', [
    'Paul ou Nadia prépare la réponse.',
    'Paul ou Nadia préparent la réponse.',
])
def test_disjunctive_subject_does_not_force_plural_or_select_member(text):
    frame=parse_utterance(text)
    groups=subjects(frame)
    collective=[g for g in groups if g.get('coordination_kind')=='OR']
    assert len(collective)==1
    assessments=[a for a in frame.structural_analysis['agreements']
                 if a['kind']=='SUBJECT_VERB' and a['head']==collective[0]['id']]
    assert assessments and all(a['status']=='UNKNOWN' for a in assessments)
    assert len(collective[0]['member_refs'])==2
    assert frame.structural_analysis['boundary']['semantic_resolution'] is False


@pytest.mark.parametrize('text', [
    'Le client qui attend une réponse prépare un message.',
    'La visiteuse qui prépare une lettre attend le jardinier.',
])
def test_relative_and_resumed_main_keep_structural_hierarchy(text):
    frame=parse_utterance(text)
    s=frame.structural_analysis
    by_id={g['id']:g for g in s['groups']}
    descriptive=s['structural_clause_relations']
    relative=[r for r in descriptive if r['kind']=='RELATIVE_MODIFIES_NOMINAL']
    resumed=[r for r in descriptive if r['kind']=='MAIN_RESUMES_ANTECEDENT']
    assert len(relative)==len(resumed)==1
    rel=by_id[relative[0]['source']]
    main=by_id[resumed[0]['source']]
    assert rel['parent']==main['id']
    assert rel['local_span'][0]>relative[0]['antecedent_span'][0]
    assert main['span'][0]<=relative[0]['antecedent_span'][0]
    assert main['span'][0]<=rel['span'][0]<=rel['span'][1]<=main['span'][1]
    assert all(r['semantic_resolution'] is False for r in descriptive)
    assert s['clause_relations']==[dict(kind=r.kind,source=r.source,target=r.target,evidence=r.evidence) for r in frame.relations]


def test_ambiguous_relative_does_not_get_invented_antecedent_hierarchy():
    frame=parse_utterance('Le script et le document qui prépare la réponse arrive.')
    unresolved=[u for u in frame.units if u.subject_ref is None and u.subject is None]
    assert unresolved
    s=frame.structural_analysis
    refs={p for r in s['structural_clause_relations'] if r['kind']=='RELATIVE_MODIFIES_NOMINAL' for p in r['predicate_refs']}
    assert not refs.intersection(u.id for u in unresolved)
    assert frame.structural_analysis['boundary']['semantic_resolution'] is False


@pytest.mark.parametrize('text,raw,source_head,expected', [
    ('Le grand chien noir regarde la maison.','Le grand chien noir','grand chien noir','chien'),
    ('Le blanc rouge arrive.','Le blanc rouge','blanc rouge','UNKNOWN'),
])
def test_ambiguous_nominal_head_does_not_masquerade_as_full_group_text(text,raw,source_head,expected):
    # The original anti-masquerading invariant remains. Lexicographic category
    # evidence now supports one construction in the first case; the contrast
    # keeps a genuinely competing pair open. Neither resolves lexical sense.
    frame=parse_utterance(text)
    sg=[g for g in subjects(frame) if g['raw']==raw][0]
    assert len(sg['head_candidates'])>1
    assert sg['head']==expected and sg['head']!=source_head
    assert sg['source_argument_head']==source_head
    assert sg['native_subject']==source_head
    assert frame.structural_analysis['boundary']['semantic_resolution'] is False
    if expected=='UNKNOWN':
        assert sg['status']=='UNRESOLVED' and not sg.get('head_selection')
        assert len(sg['construction_candidates'])>1
    else:
        proof=sg['head_selection']
        assert proof['token_ref']==sg['head_token_ref']
        assert proof['rule']=='DETERMINER_ADJECTIVES_NOUN_ADJECTIVES'
        assert proof['evidence_refs'] and proof['corpus_provenance']['status']=='READY'
        assert proof['morphological_alternatives_preserved'] is True
        assert proof['semantic_resolution'] is False and proof['verified_fact'] is False

