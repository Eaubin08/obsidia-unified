"""Bare nominal homographs: syntax evidence is neither identity nor truth."""
from copy import deepcopy
import pytest
from app.semantic.lattice.french_grammar import parse_utterance, _tokenize

@pytest.mark.parametrize('raw,predicate,subject',[
 ('Marie explique à Paul que Julien est parti.','EXPLAIN','marie'),
 ('Paul m’a dit : “Marie pense que Julien ment.”','BELIEVE','marie'),
 ('Rose explique la réponse.','EXPLAIN','rose'),
 ('Pierre pense que Julien ment.','BELIEVE','pierre'),
 ('Elle dit que Marie explique la réponse.','EXPLAIN','marie'),
 ('Marie ne parle pas.','SPEAK','marie'),
 ('Marie a expliqué la réponse.','EXPLAIN','marie'),
 ('Marie est partie.','PARTIR','marie'),
])
def test_nominal_subject_is_licensed_by_complete_construction(raw,predicate,subject):
 f=parse_utterance(raw)
 u=next(u for u in f.units if u.predicate==predicate)
 assert u.subject==subject
 assert not any(u.predicate in {'MARIER','ROSER','PIERRER'} for u in f.units)
 group=next(g for g in f.structural_analysis['groups'] if g['function']=='SUBJECT' and g['predicate_ref']==u.id)
 assert group['head']==subject
 token=next(t for t in f.structural_analysis['tokens'] if t['normalized']==subject)
 evidence=token['nominal_subject_evidence']
 assert evidence['status']=='SYNTAX_SELECTED' and evidence['noun_evidence'] and evidence['finite_evidence']
 assert evidence['corpus']['status']=='READY'
 assert evidence['semantic_resolution'] is False and evidence['verified_fact'] is False
 assert evidence['entity_identity_verified'] is False
 assert any(r['pos']=='verb' for r in token['nature_analyses'])
 assert any(r['pos']=='noun' for r in token['nature_analyses'])
 assert token['morphological_alternatives']
 assert f.boundary['memory_write'] is False and f.boundary['decision_authority']=='KX108_ONLY'

@pytest.mark.parametrize('raw',[
 'Marie Paul.','Marie, explique à Paul.','Marie ! Explique à Paul.',
 'Je marie Paul.','Paul marie Luc.','Ne marie pas Paul.',
 'Marie danser.','Marie expliquez la réponse.','MARIE explique la réponse.',
 'marie explique la réponse.',
])
def test_real_verb_or_unsupported_context_not_erased(raw):
 f=parse_utterance(raw)
 assert any(u.predicate=='MARIER' for u in f.units)
 assert not any(t.get('nominal_subject_evidence',{}).get('status')=='SYNTAX_SELECTED' for t in f.structural_analysis['tokens'])

@pytest.mark.parametrize('raw',['Marie marche.','Rose porte.','Pierre porte.'])
def test_two_nominal_verbal_readings_remain_open(raw):
 f=parse_utterance(raw)
 t=f.structural_analysis['tokens'][0]
 assert t['nominal_subject_evidence']['status']=='AMBIGUOUS'
 assert any(a['kind']=='BARE_NOMINAL_OR_VERBAL' and a['selected_reading'] is None for a in f.structural_analysis['alternatives'])
 assert any(a.startswith('subject_unresolved:bare_nominal_or_verbal:') for a in f.ambiguities)
 assert f.closure is False
 assert t['morphological_alternatives']


def test_missing_corpus_does_not_select_a_name(monkeypatch):
 import periphery.language.lexical_corpus as c
 monkeypatch.setattr(c,'corpus_identity',lambda:{'status':'UNAVAILABLE'})
 ts,_,_=_tokenize('Marie explique la réponse.')
 assert ts[0].analyses
 assert not ts[0].nominal_subject_evidence


def test_missing_nominal_evidence_cannot_be_replaced_by_capitalization(monkeypatch):
 import app.semantic.lattice.lexical_corpus as c
 lookup=c.lookup_surface_form
 monkeypatch.setattr(c,'lookup_surface_form',lambda form,lang=None:tuple(r for r in lookup(form,lang=lang) if not(form.casefold()=='marie' and r.pos=='noun')))
 ts,_,_=_tokenize('Marie explique la réponse.')
 assert ts[0].analyses
 assert not ts[0].nominal_subject_evidence


def test_p3_uses_native_subject_without_changing_actual_identity():
 f=parse_utterance('Marie explique à Paul que Julien est parti.')
 p=f.structural_analysis['communication']
 act=next(s for s in p['contexts'] if s.get('predicate_ref')==next(u.id for u in f.units if u.predicate=='EXPLAIN'))
 assert act['roles']['speaker']['status']=='DESCRIBED_ROLE'
 m=next(m for m in p['mentions'] if m['id']==act['roles']['speaker']['refs'][0])
 assert m['text']=='Marie' and m['function']=='SUBJECT'
 assert p['contexts'][0]['roles']['emitter']['refs']==[]
 assert p['contexts'][0]['roles']['speaker']['refs']==[]
 assert not any(x['kind']=='NATIVE_SUBJECT_UNESTABLISHED' for x in p['uncertainties'])
 assert p['boundary']['semantic_resolution'] is False


def test_quoted_thought_holder_is_marie_not_actual_speaker():
 p=parse_utterance('Paul m’a dit : “Marie pense que Julien ment.”').structural_analysis['communication']
 q=next(s for s in p['contexts'] if s['kind']=='QUOTED_CONTENT')
 t=next(s for s in p['contexts'] if s['kind']=='DESCRIBED_THOUGHT')
 assert t['parent_ref']==q['id'] and t['roles']['speaker']['refs']==[]
 assert next(m['text'] for m in p['mentions'] if m['id']==t['perspective_holder']['refs'][0])=='Marie'
 assert next(m for m in p['mentions'] if m['text']=='Julien')['scope_ref']==t['id']


def test_negative_speech_is_not_a_new_permission():
 f=parse_utterance('Marie ne parle pas.')
 u=next(u for u in f.units if u.predicate=='SPEAK')
 assert u.subject=='marie' and u.polarity=='negative'
 assert f.boundary['emits_act'] is False
 assert f.structural_analysis['communication']['boundary']['execution_authorized'] is False
