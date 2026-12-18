"""Nominal attachment is syntax, never factual evidence or action authority."""
import pytest
from app.semantic.lattice import french_grammar as g

@pytest.mark.parametrize('text,lemma,nominal',[
 ("Préparer un brouillon de réponse avec l'IA.",'préparer','un brouillon de réponse'),
 ('Préparer un brouillon de réponse.','préparer','un brouillon de réponse'),
 ('Préparer une fiche de contrôle.','préparer','une fiche de contrôle'),
 ("Rédiger une fiche d'information.",'rédiger',"une fiche d' information"),
 ('Vérifier la conformité de la réponse.','vérifier','la conformité de la réponse'),
 ('Lire un résumé des échanges.','lire','un résumé des échanges'),
 ('Vérifier la lisibilité du texte.','vérifier','la lisibilité du texte'),
 ('Préparer un brouillon de réponse du service.','préparer','un brouillon de réponse du service'),
])
def test_nominal_complement_belongs_to_outer_np(text,lemma,nominal):
    f=g.parse_utterance(text)
    assert [u.lemma for u in f.units]==[lemma]
    a=f.units[0].objects[0]
    assert a.text==nominal
    assert f.raw[a.span[0]:a.span[1]].replace("d'", "d' ").casefold()==nominal.casefold()
    assert not any('unattached_nominal' in x for x in f.missing)
    assert a.head in {'brouillon','fiche','conformité','résumé','lisibilité'}

@pytest.mark.parametrize('text,lemma',[
 ('Répondre à la demande du client.','répondre'),
 ('Répondre à une demande client.','répondre'),
 ('Rédiger une réponse à une demande client.','rédiger'),
 ('Vérifier la conformité de la réponse à la demande.','vérifier'),
 ('Vérifier la conformité du texte à la consigne.','vérifier'),
])
def test_preposition_determiner_corpus_noun_not_extra_predicate(text,lemma):
    f=g.parse_utterance(text)
    assert [u.lemma for u in f.units]==[lemma]
    assert not any(u.lemma in {'demander','consigner'} for u in f.units)
    assert not f.missing

@pytest.mark.parametrize('text',[
 ('Le client demande une réponse.'),('Paul la demande.'),('Paul le demande à Marie.'),
 ('La cliente demande une confirmation.'),
])
def test_real_demander_and_clitic_survive(text):
    assert any(u.lemma=='demander' for u in g.parse_utterance(text).units)

@pytest.mark.parametrize('text',[
 "Préparer une réponse avec l'IA.","Préparer un brouillon de réponse avec l'IA.",
 'Préparer une fiche de contrôle avec un outil.',
])
def test_bare_avec_retains_real_ambiguity(text):
    f=g.parse_utterance(text)
    assert len(f.units)==1
    b=next(b for b in f.oblique_arguments if b.marker=='avec')
    assert b.role=='UNRESOLVED' and b.unit==f.units[0].id
    assert f.raw[b.span[0]:b.span[1]].casefold().startswith('avec ')
    assert not f.closure
    assert any(x.startswith('oblique_role_unresolved:') for x in f.closure_blockers)
    assert not f.missing

@pytest.mark.parametrize('tail',["en utilisant l'IA", "à l'aide de l'IA", "au moyen de l'IA"])
def test_explicit_instrument_construction_distinct_from_avec(tail):
    f=g.parse_utterance('Préparer un brouillon de réponse '+tail+'.')
    assert len(f.units)==1 and not f.missing
    assert any(b.role=='INSTRUMENT' for b in f.oblique_arguments)

def test_no_noun_complement_crosses_negated_predicate():
    f=g.parse_utterance('Préparer une réponse sans transmettre de données privées.')
    assert [u.lemma for u in f.units]==['préparer','transmettre']
    transmit=f.units[1]
    assert transmit.polarity=='negative' and transmit.negation_confirmed
    assert 'transmettre' not in f.units[0].objects[0].text

@pytest.mark.parametrize('text,lemma',[
 ('Préparer un brouillon pour vérifier la réponse.','vérifier'),
 ('Préparer un brouillon de réponse puis vérifier le résultat.','vérifier'),
 ('Le client demande de préparer une réponse.','préparer'),
])
def test_verbal_boundaries_are_never_absorbed(text,lemma):
    f=g.parse_utterance(text)
    assert any(u.lemma==lemma for u in f.units)
    assert len(f.units)>=2

def test_unknown_nominal_material_not_deleted():
    text='Préparer un brouillon de florvaxium.';f=g.parse_utterance(text)
    assert 'florvaxium' in str(f) and not f.closure
    assert f.missing or f.unresolved_references

def test_no_corpus_no_new_nominal_proof(monkeypatch):
    from app.semantic.lattice import lexical_corpus
    monkeypatch.setattr(lexical_corpus,'lookup_surface_form',lambda *a,**k:())
    f=g.parse_utterance('Vérifier la conformité de la réponse à la demande.')
    assert any(u.lemma=='demander' for u in f.units) or f.missing
    assert not any(x.startswith('corpus_prep_nominal:') for x in f.orthography_flags)

@pytest.mark.parametrize('text,lemma',[
 ('Paul a préparé une réponse.','préparer'),
 ('Les données sont privées.','priver'),
 ('La tâche entreprise.','entreprendre'),
 ('Le client demande de lancer le script.','lancer'),
])
def test_true_verbs_or_participles_never_disappear(text,lemma):
    assert any(u.lemma==lemma for u in g.parse_utterance(text).units)

def test_postnominal_adjective_is_in_object_not_a_false_event():
    f=g.parse_utterance('Préparer une réponse sans transmettre de données privées.')
    u=next(u for u in f.units if u.lemma=='transmettre')
    assert u.polarity=='negative' and u.negation_confirmed
    assert u.objects[0].text=='de données privées'
    assert not any(v.lemma=='priver' for v in f.units)

def test_agreement_missing_never_certifies_postnominal_adjective(monkeypatch):
    from app.semantic.lattice import lexical_corpus
    from dataclasses import replace
    original=lexical_corpus.lookup_surface_form
    def no_agreement(*a,**k):return tuple(replace(r,gender='',number='') for r in original(*a,**k))
    monkeypatch.setattr(lexical_corpus,'lookup_surface_form',no_agreement)
    f=g.parse_utterance('Préparer une réponse sans transmettre de données privées.')
    assert any(u.lemma=='priver' for u in f.units)

def test_structured_but_unresolved_oblique_never_admits_operational_chain():
    from tests.integration_cognition.test_brody_operational_composition import specification,BRIEF
    from apps.obsidia_api.brody_editorial_composition import compose_native_editorial
    f=g.parse_utterance("Une petite entreprise préparerait un brouillon de réponse avec l'IA.")
    assert not f.missing and any(x.startswith('oblique_role_unresolved:') for x in f.closure_blockers)
    r=compose_native_editorial(BRIEF,operational_brief=specification(),require_operational=True)
    assert r['status']=='HOLD' and r['draft'] is None
    q=r['operational_qualification']
    assert q['reason']=='OPERATIONAL_MEANING_UNRESOLVED'
    assert q['diagnostics']['closure_blockers']==list(f.closure_blockers)

@pytest.mark.parametrize('name',['Marie','Pierre'])
def test_bare_capitalized_head_not_silently_a_common_noun(name):
    f=g.parse_utterance('Paul lance le test de '+name+'.')
    assert not f.closure and f.missing
    assert name.casefold() in str(f).casefold()

def test_lowercase_common_noun_complement_still_works():
    f=g.parse_utterance('Préparer un mur de pierre.')
    assert f.units[0].objects[0].text=='un mur de pierre'
    assert not f.missing

def test_explicit_determiner_licenses_capitalized_nominal_structure():
    f=g.parse_utterance('Préparer un mur de la Pierre.')
    assert f.units[0].objects[0].text=='un mur de la pierre'
    assert not f.missing and f.boundary['readonly']

def test_original_case_survives_apostrophe_repair():
    toks,_,_=g._tokenize("Préparer une fiche d Information.")
    assert next(t for t in toks if t.low=='information').raw_form=='Information'
    assert next(t for t in toks if t.low=="d'").raw_form=='d'

def test_missing_raw_case_cannot_license_new_bare_nominal_complement():
    toks,_,_=g._tokenize('un mur de pierre')
    for t in toks:t.raw_form=None
    a,j=g._np_from(toks,0)
    assert a.text=='un mur' and j<len(toks)

@pytest.mark.parametrize('text',['Il apprend à le lancer.','Préparer un brouillon pour le lancer.'])
def test_prepositional_clitic_before_infinitive_is_not_a_noun(text):
    f=g.parse_utterance(text)
    assert any(u.lemma=='lancer' for u in f.units)
    assert 'corpus_prep_nominal:lancer' not in f.orthography_flags
