"""Independent reviewer script: run via stdin from the clone root."""
import sys,os,json,sqlite3
from pathlib import Path
from copy import deepcopy
sys.dont_write_bytecode=True
DB=(Path.cwd()/'data/linguistic_corpus/lexicon.db').resolve();connect=sqlite3.connect
guard=dict(network=0,subprocess=0,writes=0,private_reads=0,sqlite_readonly=0)
def ro(path,*a,**kw):
 assert str(path) in (str(DB),DB.as_uri()+'?mode=ro')
 kw.pop('uri',None);c=connect(DB.as_uri()+'?mode=ro',*a,uri=True,**kw);c.execute('PRAGMA query_only=ON');guard['sqlite_readonly']+=1;return c
sqlite3.connect=ro
def audit(event,args):
 if event=='socket.connect':guard['network']+=1;raise RuntimeError('NETWORK')
 if event=='subprocess.Popen':guard['subprocess']+=1;raise RuntimeError('SUBPROCESS')
 if event=='open' and isinstance(args[0],(str,bytes)):
  name=os.fsdecode(args[0]);mode=args[1];flags=args[2]
  if name.upper()=='NUL':return
  if Path(name).name.upper() in {'SESSION_LEDGER.JSONL','SESSION_INDEX.JSON'} or '/_local_audits/brody_sessions/' in name.lower().replace(chr(92),'/'):guard['private_reads']+=1;raise RuntimeError('PRIVATE')
  if (isinstance(mode,str) and any(c in mode for c in 'wax+')) or (flags is not None and flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)):guard['writes']+=1;raise RuntimeError('WRITE')
sys.addaudithook(audit)
from app.semantic.lattice.communication import digest
from app.semantic.lattice.french_grammar import parse_utterance as parse
from app.semantic.lattice.meaning_modifiers import project_meaning_modifiers
from app.semantic.lattice.expressive_structures import analyze_verse_form as verse,project_expressive_structures as project,verify_composition as check
out={}
text='ici\npartout\nici'
def packet(text):
 return dict(schema='BRODY_P6_PHONETIC_EVIDENCE_V1',text_sha256=digest(text),sources=[dict(id='probe',record_ref='TEST_FIXTURE:independent',resource_sha256='1'*64,language='fr',system='IPA',kind='TEST_FIXTURE')],lines=[dict(line_ref='line:'+str(i+1),alternatives=[dict(id='a',source_ref='probe',context='CONNECTED_LINE_PRONUNCIATION',unresolved_phenomena=[],syllables=[dict(onset=[],nucleus=[n],coda=[])])]) for i,n in enumerate(['i','u','i'])])
p=packet(text);before=deepcopy(p);r=verse(text,phonetic_evidence=p);assert p==before and r['phonetic_tail_scheme']==[0,1,0]
f=parse(text);good=[dict(kind='PHONETIC_TAIL_SCHEME',scheme='ABA'),dict(kind='PHONETIC_SYLLABLE_COUNT',count=1)]
c=check(f,good,phonetic_evidence=p);assert c['verdict']=='PASS' and not c['phonetic_conformity_established'];assert all(x['evidence']=='CONDITIONAL_ON_SUPPLIED_EVIDENCE' for x in c['checks'])
assert check(f,[dict(kind='PHONETIC_TAIL_SCHEME',scheme='ABB')],phonetic_evidence=p)['verdict']=='FAIL'
for kind in ['METER','RHYME_SCHEME']:
 assert check(f,[dict(kind=kind,count=1,scheme='ABA')],phonetic_evidence=p)['verdict']=='UNKNOWN'
assert check(f,good)['verdict']=='UNKNOWN';out['conditional_partition_not_rhyme']='PASS'
p2=deepcopy(p);v=deepcopy(p2['lines'][0]['alternatives'][0]);v['id']='b';v['syllables'].insert(0,dict(onset=[],nucleus=['a'],coda=[]));p2['lines'][0]['alternatives'].append(v)
r=verse(text,phonetic_evidence=p2);assert r['phonetic_tail_scheme']==[0,1,0] and r['lines'][0]['phonetic_syllable_counts']==[1,2]
assert check(f,[dict(kind='PHONETIC_SYLLABLE_COUNT',count=1)],phonetic_evidence=p2)['verdict']=='UNKNOWN';out['all_alternatives_retained']='PASS'
p3=deepcopy(p);p3['lines'].pop();assert check(f,good,phonetic_evidence=p3)['verdict']=='UNKNOWN';out['partial_coverage']='PASS'
p4=deepcopy(p);p4['lines'][0]['alternatives'][0]['unresolved_phenomena']=['LIAISON'];assert verse(text,phonetic_evidence=p4)['phonetic_tail_scheme'] is None;assert check(f,good,phonetic_evidence=p4)['verdict']=='UNKNOWN';out['open_context']='PASS'
p4=deepcopy(p);p4['lines'][0]['alternatives'][0]['syllables'][0]['nucleus']=['\u0259\u02d0'];assert verse(text,phonetic_evidence=p4)['phonetic_tail_scheme'] is None;out['long_schwa_stays_open']='PASS'
for fault in ['hash','duplicate','empty_nucleus','kind_list']:
 bad=deepcopy(p)
 if fault=='hash':bad['text_sha256']='0'*64
 elif fault=='duplicate':bad['lines'].append(deepcopy(bad['lines'][0]))
 elif fault=='kind_list':bad['sources'][0]['kind']=[]
 else:bad['lines'][0]['alternatives'][0]['syllables'][0]['nucleus']=[]
 try:verse(text,phonetic_evidence=bad)
 except ValueError:pass
 else:raise AssertionError(fault)
out['malformed_rejected']='PASS'
f=parse('Paul peut ne pas partir.');before=deepcopy(f);p5=project_meaning_modifiers(f);r=project(f);assert f==before and r['native_meaning']==p5;assert not r['boundary']['memory_write'] and not r['boundary']['execution_authorized'];out['native_p5_preserved']='PASS'
f=parse("Avoir un \u0153il d'aigle.");r=project(f);assert r['documented_usage_candidates']
for c in r['documented_usage_candidates']:
 assert c['lexical_evidence']['source_id']=='xmlittre_fr'
 assert f.raw[slice(*c['expression_span'])].casefold()==c['lexical_evidence']['definition'][slice(*c['definition_span'])].casefold()
 assert c['interpretation']=='SOURCE_DOCUMENTED_USAGE_ONLY' and 'LITERAL_CANDIDATE' in c['alternatives']
assert not project(parse("Avoir un petit \u0153il d'aigle."))['documented_usage_candidates'];r=project(parse('Cet homme est un lion.'));assert r['lexical_usage_notes'] and not r['documented_usage_candidates'];out['real_documentary_usage_only']='PASS'
print(json.dumps(dict(checks=out,guard=guard),sort_keys=True))
