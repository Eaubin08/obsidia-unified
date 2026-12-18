"""P4 contractual checks: structural support never creates meaning or authority."""
from copy import deepcopy
from dataclasses import replace
import importlib
import pytest
from app.semantic.lattice.french_grammar import parse_utterance

def api():return importlib.import_module('app.semantic.lattice.structural_deciphering')
def result(text,**kwargs):return api().decipher_frame(parse_utterance(text),**kwargs)
def group(result,raw):return next(g for g in result['groups'] if g['raw']==raw)
def native_group(frame,raw):return next(g for g in frame.structural_analysis['groups'] if g['raw']==raw)

@pytest.mark.parametrize('text,subject,obj,unknown',[
 ('Le maviron transporte trois nérules.','Le maviron','trois nérules',{'maviron','nérules'}),
 ('Une torbule traverse le seluron.','Une torbule','le seluron',{'torbule','seluron'}),
])
def test_unknown_words_have_written_functions_not_invented_meanings(text,subject,obj,unknown):
 r=result(text)
 assert group(r,subject)['function']=='SUBJECT'
 assert group(r,obj)['function']=='DIRECT_OBJECT'
 ts={t['normalized']:t for t in r['tokens']}
 assert all(ts[w]['semantic_status']=='UNKNOWN' and ts[w]['lexical_status']=='UNATTESTED' for w in unknown)
 assert all(c['semantic_resolution'] is False for c in r['candidates'])
 assert r['boundary']['memory_write'] is False and r['boundary']['decision_authority']=='KX108_ONLY'

def test_word_order_changes_relations_not_just_a_bag_of_words():
 a=result('Le chat poursuit le chien.');b=result('Le chien poursuit le chat.')
 assert group(a,'Le chat')['function']=='SUBJECT' and group(a,'le chien')['function']=='DIRECT_OBJECT'
 assert group(b,'Le chien')['function']=='SUBJECT' and group(b,'le chat')['function']=='DIRECT_OBJECT'
 assert any(d['relation']=='SUBJECT' for d in a['dependencies'])

@pytest.mark.parametrize('text',['Les chien arrivent.','Le grande chien noire regarde la maison.'])
def test_incompatible_candidates_have_specific_native_constraints(text):
 r=result(text);bad=[c for c in r['candidates'] if c['status']=='ELIMINATED']
 assert bad
 for c in bad:
  assert c['elimination_refs'] and c['scope']=='THIS_NATIVE_NOMINAL_CONSTRUCTION'
  for ref in c['elimination_refs']:
   rule=next(k for k in r['constraints'] if k['id']==ref)
   assert rule['status']=='INCOMPATIBLE' and rule['rule_id'] in r['rule_definitions']
   assert rule['input_refs'] and rule['implementation']
 assert r['semantic_resolution'] is False

def test_compatible_witnesses_survive_without_becoming_a_proof_of_meaning():
 r=result('Le grand chien noir regarde la maison.')
 g=group(r,'Le grand chien noir')
 assert any(c['status']=='COMPATIBLE_NOT_PROVEN' and c['head']=='chien' for c in r['candidates'] if c['group_ref']==g['id'])
 assert r['boundary']['verified_fact'] is False

def test_positive_head_selection_does_not_delete_morphological_alternatives():
 f=parse_utterance('Le grand chien noir regarde la maison.');r=api().decipher_frame(f)
 for t in f.structural_analysis['tokens']:
  out=next(x for x in r['tokens'] if x['id']==t['id'])
  assert out['nature_candidates']==t['nature_candidates'] and out['nature_analyses']==t['nature_analyses']
 assert group(r,'Le grand chien noir')['native_head_selection']==native_group(f,'Le grand chien noir')['head_selection']

def test_real_nominal_ambiguity_is_not_arbitrarily_selected():
 r=result('Le blanc rouge arrive.');g=group(r,'Le blanc rouge')
 assert g['native_head']=='UNKNOWN'
 surviving=[c for c in r['candidates'] if c['group_ref']==g['id'] and c['status']!='ELIMINATED']
 assert len({c['head_token_ref'] for c in surviving})>=2
 assert r['ambiguities']

@pytest.mark.parametrize('text',['Préparez-vous le document ?','Le robot qui prépare la réponse transporte le dossier.','à Nadia, pas à Paul'])
def test_inversion_embedding_and_ellipsis_keep_native_groups_and_dependencies(text):
 f=parse_utterance(text);before=deepcopy(f.structural_analysis);r=api().decipher_frame(f)
 assert f.structural_analysis==before
 assert r['dependencies']==before['dependencies']
 assert [(g['id'],g['raw'],g['function']) for g in r['groups']]==[(g['id'],g['raw'],g['function']) for g in before['groups']]
 if not f.units:assert not r['predicates']
 if text.startswith('Préparez'):assert any(g['function']=='SUBJECT' and 'vous' in g['raw'].lower() for g in r['groups'])
 if 'robot qui' in text:assert r['structural_clause_relations']

@pytest.mark.parametrize('text',['Paul dit : « Je reviendrai. »','Marie explique à Paul : « Je reviendrai. »'])
def test_p3_local_reference_is_consumed_without_a_new_speaker_resolver(text):
 from app.semantic.lattice.communication import project_communication
 f=parse_utterance(text);p=project_communication(f);before=deepcopy(p)
 r=api().decipher_frame(f,communication=p)
 assert p==before and r['communication_references']==p['references']
 bound=[x['reference_binding'] for x in r['communication_references'] if x.get('reference_binding',{}).get('status')=='SOURCE_BOUND_REFERENCE']
 assert bound and all(x['semantic_resolution'] is False and x['verified_fact'] is False for x in bound)
 assert all(x['deictic_scope_ref'].startswith('quote:') for x in bound)

def session(texts):
 from apps.obsidia_api.brody_user_expression_calibration import calibrate_session_expressions
 scope=dict(emitter_id='p4-speaker',session_id='p4-session',scope_id='p4-scope')
 turns=[dict(id='t'+str(i+1),text=t,source_ref='synthetic:p4:'+str(i),role='user',declarations=[],perspective_id=None,**scope) for i,t in enumerate(texts)]
 return calibrate_session_expressions(turns,**scope)['dialogue_structure']
BASE=['Le directeur a parlé au responsable.','Il doit répondre demain.']
def test_p2_clarification_versions_and_explicit_exclusions_are_reused():
 prefix=session(BASE);full=session(BASE+['Je parle du responsable, pas du directeur.']);before=deepcopy(full)
 a=api().decipher_dialogue(prefix);b=api().decipher_dialogue(full)
 assert full==before and b['versions'][:2]==a['versions']
 assert not a['eliminated_references']
 assert b['eliminated_references'] and b['reference_interpretations']==full['reference_interpretations']
 assert all(x['basis']=='P2_EXPLICIT_SOURCE_BOUND_EXCLUSION' for x in b['eliminated_references'])
 assert b['boundary']['memory_write'] is False and b['boundary']['verified_fact'] is False

def test_p2_competing_clarifications_never_choose_the_last_one():
 d=session(BASE+['Je parle du responsable, pas du directeur.','Je parle du directeur, pas du responsable.'])
 r=api().decipher_dialogue(d)
 assert not r['eliminated_references']
 assert any(x['status']=='CONFLICTING_CLARIFICATIONS' for x in r['reference_interpretations'])

def test_p2_unsubstantiated_overlay_cannot_eliminate_a_candidate():
 d=session(BASE+['Je parle du responsable, pas du directeur.'])
 for x in d['reference_interpretations']:x['revisions']=[]
 assert not api().decipher_dialogue(d)['eliminated_references']

@pytest.mark.parametrize('flag,value',[('memory_write',True),('verified_fact',True),('decision_authority','OTHER')])
def test_bad_authority_or_memory_boundaries_are_refused(flag,value):
 f=parse_utterance('Le chat poursuit le chien.');sa=deepcopy(f.structural_analysis);sa['boundary'][flag]=value
 with pytest.raises(ValueError):api().decipher_frame(replace(f,structural_analysis=sa))

def test_missing_or_mismatched_p1_provenance_is_refused():
 f=parse_utterance('Le chat poursuit le chien.');sa=deepcopy(f.structural_analysis);sa['provenance']['source_sha256']='0'*64
 with pytest.raises(ValueError):api().decipher_frame(replace(f,structural_analysis=sa))

def test_p3_different_expression_cannot_supply_a_reference():
 from app.semantic.lattice.communication import project_communication
 with pytest.raises(ValueError):api().decipher_frame(parse_utterance('Paul parle.'),communication=project_communication(parse_utterance('Nadia parle.')))

def test_missing_corpus_does_not_invent_lexical_meaning(monkeypatch):
 from periphery.language import lexical_corpus
 monkeypatch.setattr(lexical_corpus,'corpus_identity',lambda:{'status':'UNAVAILABLE'})
 r=result('Une velunqx traverse le maridonqx.')
 assert r['source_corpus']['status']=='UNAVAILABLE' and r['boundary']['semantic_resolution'] is False
 assert not any(c['status']=='ELIMINATED' for c in r['candidates'] if c['head'] in {'velunqx','maridonqx'})

def test_snapshot_canonical_fields_and_history_are_never_modified():
 f=parse_utterance('Le grand chien noir regarde la maison.');before=deepcopy(f)
 api().decipher_frame(f)
 assert f==before and f.closure==before.closure


def test_unknown_constraints_are_not_classified_as_compatible():
 r=result('Une torbule traverse le seluron.')
 assert r['open_candidates']
 assert not set(r['open_candidates']) & set(r['compatible_candidates'])
 assert not set(r['eliminated_candidates']) & (set(r['open_candidates']) | set(r['compatible_candidates']))
 assert set(c['id'] for c in r['candidates'])==set(r['open_candidates']) | set(r['compatible_candidates']) | set(r['eliminated_candidates'])

def test_original_contradiction_and_closure_signals_are_not_erased():
 f=parse_utterance('Le chat poursuit le chien.')
 f=replace(f,contradictions=('synthetic:preserved_conflict',))
 r=api().decipher_frame(f)
 assert r['source_contradictions']==['synthetic:preserved_conflict'] and r['status']=='PARTIAL'
 assert f.contradictions==('synthetic:preserved_conflict',)


@pytest.mark.parametrize('field',['emitter_id','session_id','scope_id','perspective_id','raw_sha256','source_ref'])
def test_p2_exclusions_cannot_cross_native_turn_provenance(field):
 d=session(BASE+['Je parle du responsable, pas du directeur.'])
 source=next(t for t in d['turns'] if t['turn_ref']=='t3')
 source[field]='foreign'
 assert not api().decipher_dialogue(d)['eliminated_references']

def test_internally_matching_revision_and_relation_still_require_original_turn_hash():
 d=session(BASE+['Je parle du responsable, pas du directeur.'])
 for r in d['relations']:
  if r['kind']=='CLARIFICATION':r['raw_sha256']='0'*64
 for i in d['reference_interpretations']:
  for r in i['revisions']:r['raw_sha256']='0'*64
 assert not api().decipher_dialogue(d)['eliminated_references']

def test_native_partial_or_unknown_agreement_is_not_promoted_to_structural_closure():
 f=parse_utterance('Une torbule traverse le seluron.')
 assert any(a['status']=='UNKNOWN' for a in f.structural_analysis['agreements'])
 assert api().decipher_frame(f)['status']=='PARTIAL'
