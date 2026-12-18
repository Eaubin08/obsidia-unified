"""Contractual fixture: explicit hypothetical brief, NOT discovered business evidence."""
import copy,hashlib,json
import pytest
from apps.obsidia_api import brody_editorial_composition as e
from app.semantic.lattice.french_grammar import parse_utterance,project_editorial_brief
BRIEF="Rédige une publication LinkedIn expliquant Comment une petite entreprise peut utiliser l'IA pour améliorer son service client sans perdre le contact humain ?"
def specification(brief=BRIEF, *, other=False):
    criterion='la conformité de la réponse à la demande' if not other else 'la conformité du texte à la consigne'
    return {'schema':'BRODY_OPERATIONAL_BRIEF_V1','origin':'EXPLICIT_OPERATIONAL_BRIEF',
      'brief_sha256':e.digest(brief),'subject_sha256':e.digest(project_editorial_brief(parse_utterance(brief))['subject']),
      'epistemic_status':'HYPOTHETICAL_NOT_VERIFIED','verified_fact':False,'validated_causal_proof':False,
      'constraints':['HUMAN_REVIEW_BEFORE_USE','NO_PRIVATE_DATA'],
      'criterion':{'object':criterion,'status':'PROPOSED_OBSERVATION','observed_value':None,'expected_value':'CONFORME'},
      'steps':[
        {'id':'select','stage':'ACTION','action':'choisir','object':'une demande client répétitive' if not other else 'un texte court','depends_on':[]},
        {'id':'prepare','stage':'ACTION','action':'préparer','object':"un brouillon de réponse avec l'IA" if not other else 'un brouillon du texte','depends_on':['select']},
        {'id':'review','stage':'VERIFICATION','action':'relire','object':'le brouillon','depends_on':['prepare']},
        {'id':'observe','stage':'OBSERVATION','action':'vérifier','object':criterion,'depends_on':['review']},
        {'id':'decide','stage':'DECISION','action':'comparer','object':criterion,'depends_on':['observe']}],
      'decision_rule':'CONTINUE_IF_CONFORMANT_ELSE_REVISE'}

@pytest.fixture(scope='module')
def pair():
    out={v:e.compose_native_editorial(BRIEF,version=v,operational_brief=specification(),require_operational=True) for v in ('V1','V2')}
    for value in out.values():assert value['status']=='DRAFT_AVAILABLE',value['hold_reasons']
    return out

@pytest.mark.parametrize('version',['V1','V2'])
def test_native_how_to_has_admitted_operational_chain(pair,version):
    r=pair[version]
    assert r['status']=='DRAFT_AVAILABLE',r['hold_reasons']
    op=r['operational_qualification'];assert op['status']=='HYPOTHETICAL_PLAN_ADMITTED'
    assert op['verified_fact'] is False and op['validated_causal_proof'] is False
    assert op['criterion']['observed_value'] is None
    assert [p['step_id'] for p in op['propositions']]==['select','prepare','review','observe','decide']
    for p in op['propositions']:
        assert all(p.get(k) for k in ('actor','action','object','constraints','observation_criterion','verification','provenance'))
        assert p['epistemic_status']=='HYPOTHETICAL_NOT_VERIFIED'
    text=r['draft']['text']
    for word in ('demande','brouillon','relir','conformité','poursuivre','modifier'):assert word in text
    assert r['draft']['factual_claims']==[] and r['memory_status']=='MEMORY_WRITE_HOLD'
    assert e.validate_native_editorial_artifact(r,brief=BRIEF)

@pytest.mark.parametrize('version',['V1','V2'])
def test_bare_goal_cannot_be_reported_as_operational(version):
    r=e.compose_native_editorial(BRIEF,version=version,require_operational=True)
    assert r['status']=='HOLD' and r['draft'] is None
    assert 'OPERATIONAL_CONTENT_UNAVAILABLE' in r['hold_reasons']

@pytest.mark.parametrize('mutation',['missing_criterion','missing_object','observed','fact','causal','qwen','b8','scope','cycle','missing_dependency','unknown','contradiction','unrelated_step'])
def test_bad_operational_source_never_admitted(mutation):
    p=specification()
    if mutation=='missing_criterion':p.pop('criterion')
    elif mutation=='missing_object':p['steps'][1].pop('object')
    elif mutation=='observed':p['criterion']['observed_value']='CONFORME'
    elif mutation=='fact':p['verified_fact']=True
    elif mutation=='causal':p['validated_causal_proof']=True
    elif mutation=='qwen':p['origin']='QWEN'
    elif mutation=='b8':p['b8_attestation']={'verified':True}
    elif mutation=='scope':p['subject_sha256']='0'*64
    elif mutation=='cycle':p['steps'][0]['depends_on']=['decide']
    elif mutation=='missing_dependency':p['steps'][2]['depends_on']=['absent']
    elif mutation=='unknown':p['steps'][1]['object']='une demande client florvaxium'
    elif mutation=='contradiction':p['steps'][2]['object']='le brouillon et ne pas relire le brouillon'
    else:p['steps'][1]['object']='une centrale nucléaire'
    r=e.compose_native_editorial(BRIEF,operational_brief=p,require_operational=True)
    assert r['status']=='HOLD' and r['draft'] is None

def test_dependencies_not_input_order_drive_selection(pair):
    p=specification();p['steps'].reverse()
    r=e.compose_native_editorial(BRIEF,operational_brief=p,require_operational=True)
    assert r['status']=='DRAFT_AVAILABLE'
    assert r['draft']['text']==pair['V1']['draft']['text']

@pytest.mark.parametrize('verdict',['HOLD','BLOCK'])
@pytest.mark.parametrize('version',['V1','V2'])
def test_governance_preserved(verdict,version):
    r=e.compose_native_editorial(BRIEF,version=version,operational_brief=specification(),require_operational=True,
       gate_snapshot={'gate_verdict':verdict,'fail_closed_hold':True,'decision_authority':'KX108_ONLY'})
    assert r['status']=='HOLD' and not r['draft']

@pytest.mark.parametrize('field',['operational_brief','operational_qualification','editorial_plan','provenance','draft'])
def test_replay_rejects_mutated_operational_lineage(pair,field):
    r=copy.deepcopy(pair['V2']);r[field]={}
    assert not e.validate_native_editorial_artifact(r,brief=BRIEF)

def test_other_goal_does_not_select_client_steps():
    brief="Rédige une publication LinkedIn expliquant comment une entreprise utilise un outil pour améliorer son texte."
    r=e.compose_native_editorial(brief,operational_brief=specification(brief,other=True),require_operational=True)
    assert r['status']=='DRAFT_AVAILABLE',r['hold_reasons']
    assert 'demande client' not in r['draft']['text'] and 'service client' not in r['draft']['text']
    assert 'consigne' in r['draft']['text']

def test_cross_subject_plan_is_refused():
    brief="Rédige une publication LinkedIn expliquant comment une entreprise utilise un outil pour améliorer son texte."
    r=e.compose_native_editorial(brief,operational_brief=specification(),require_operational=True)
    assert r['status']=='HOLD' and not r['draft']

@pytest.mark.parametrize('constraints',[None,{},['HUMAN_REVIEW_BEFORE_USE',[]],['HUMAN_REVIEW_BEFORE_USE']*2])
def test_malformed_constraints_hold_instead_of_exception(constraints):
    p=specification();p['constraints']=constraints
    r=e.compose_native_editorial(BRIEF,operational_brief=p,require_operational=True)
    assert r['status']=='HOLD' and r['draft'] is None

@pytest.mark.parametrize('field,value',[('stage',[]),('action',None),('object',{}),('depends_on',None)])
def test_malformed_step_hold_instead_of_exception(field,value):
    p=specification();p['steps'][0][field]=value
    r=e.compose_native_editorial(BRIEF,operational_brief=p,require_operational=True)
    assert r['status']=='HOLD' and r['draft'] is None

@pytest.mark.parametrize('field,value',[('object','des gains de 30 %'),('expected_value','VERIFIED'),('status','OBSERVED')])
def test_unverified_embedded_result_is_never_laundered(field,value):
    p=specification();p['criterion'][field]=value
    p['steps'][-1]['object']=p['steps'][-2]['object']=p['criterion']['object']
    r=e.compose_native_editorial(BRIEF,operational_brief=p,require_operational=True)
    assert r['status']=='HOLD' and r['draft'] is None

def test_actual_ir_gap_is_retained_not_relabelled_as_supported():
    from app.semantic.lattice.native_realization import realize_semantic_relation
    f=parse_utterance(realize_semantic_relation('Une petite entreprise','préparer',"un brouillon de réponse avec l'IA",mood='conditional')['text'])
    r=e.compose_native_editorial(BRIEF,operational_brief=specification(),require_operational=True)
    q=r['operational_qualification']
    if q['status']=='HOLD':
        assert not f.closure and r['draft'] is None
        assert q['diagnostics']['step_id']=='prepare'
        assert q['diagnostics']['missing']==list(f.missing)
        if f.missing:
            assert q['reason']=='OPERATIONAL_RELATION_UNRESOLVED'
        else:
            assert q['reason']=='OPERATIONAL_MEANING_UNRESOLVED'
            assert q['diagnostics']['closure_blockers']==list(f.closure_blockers)
    else:
        assert f.closure and len(f.units)==1


def test_unknown_really_reaches_content_qualifier():
    p=specification();p['steps'][0]['object']='une demande client florvaxium'
    r=e.compose_native_editorial(BRIEF,operational_brief=p,require_operational=True)
    assert r['operational_qualification']['reason']=='ESSENTIAL_UNRESOLVED_OPERATIONAL_CONTENT'
    assert r['draft'] is None

@pytest.mark.parametrize('mutation',['authority','readonly','write','schema','unknown_type'])
def test_noncanonical_qualification_never_admitted(mutation,monkeypatch):
    from periphery.language import unknown_qualifier as module
    original=module.qualify_unknowns
    def changed(**kwargs):
        result=original(**kwargs)
        field,value={'authority':('decision_authority','OTHER'), 'readonly':('readonly',False),
            'write':('memory_write',True),'schema':('schema','OTHER'),
            'unknown_type':('unresolved_unknowns',None)}[mutation]
        result[field]=value
        return result
    monkeypatch.setattr(module,'qualify_unknowns',changed)
    r=e.compose_native_editorial(BRIEF,operational_brief=specification(),require_operational=True)
    assert r['operational_qualification']['reason']=='OPERATIONAL_QUALIFICATION_UNAVAILABLE'
    assert r['draft'] is None

def test_corpus_or_canon_unavailable_never_falls_back(monkeypatch):
    from periphery.language import lexical_calibrator as module
    monkeypatch.setattr(module,'calibrate_lexical_knownness',lambda *a,**k:{'status':'SOURCE_UNAVAILABLE','unknowns':[]})
    r=e.compose_native_editorial(BRIEF,operational_brief=specification(),require_operational=True)
    assert r['operational_qualification']['reason']=='OPERATIONAL_QUALIFICATION_UNAVAILABLE'
    assert r['draft'] is None

def test_main_request_snapshot_not_overwritten_by_fragment_qualification():
    baseline=e.compose_native_editorial(BRIEF)
    held=e.compose_native_editorial(BRIEF,operational_brief=specification(),require_operational=True)
    assert baseline['pre_reasoning']==held['pre_reasoning']
    assert baseline['uncertainties']==held['uncertainties']
    assert held['decision_authority']=='KX108_ONLY' and held['memory_status']=='MEMORY_WRITE_HOLD'

@pytest.mark.parametrize('version',['V1','V2'])
def test_v2_main_idea_mapping_only_when_operational_chain_is_admitted(version):
    r=e.compose_native_editorial(BRIEF,operational_brief=specification(),require_operational=True,version=version)
    # This regression must never accept a fragment or the default generic draft.
    assert r['status']=='HOLD' and r['draft'] is None
    assert r['operational_qualification']['diagnostics']['step_id']=='prepare'

def test_external_operational_requirement_cannot_accept_an_ordinary_draft():
    ordinary=e.compose_native_editorial(BRIEF)
    assert e.validate_native_editorial_artifact(ordinary,brief=BRIEF)
    assert not e.validate_native_editorial_artifact(ordinary,brief=BRIEF,require_operational=True)
