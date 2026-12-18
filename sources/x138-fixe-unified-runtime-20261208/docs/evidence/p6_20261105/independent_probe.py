"""Independent reviewer probe. From clone root: Get-Content -Raw this_file | python -B -"""
import sys,os,json,sqlite3
from pathlib import Path
from copy import deepcopy
sys.dont_write_bytecode=True
DB=(Path.cwd()/'data/linguistic_corpus/lexicon.db').resolve(); connect=sqlite3.connect
guard=dict(network=0,subprocess=0,writes=0,private_reads=0,sqlite_readonly=0)
def ro(path,*a,**kw):
 p=Path(str(path)).resolve();assert p==DB;kw.pop('uri',None);c=connect(p.as_uri()+'?mode=ro',*a,uri=True,**kw);c.execute('PRAGMA query_only=ON');guard['sqlite_readonly']+=1;return c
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
from app.semantic.lattice.french_grammar import parse_utterance as parse
from app.semantic.lattice.meaning_modifiers import project_meaning_modifiers
from app.semantic.lattice.expressive_structures import project_expressive_structures as project,analyze_verse_form,verify_composition
out={}
f=parse('Paul peut ne pas partir.');before=deepcopy(f);p5=project_meaning_modifiers(f);r=project(f)
assert f==before and r['native_meaning']==p5 and r['literal_readings'][0]['operators']==p5['operators']
assert not r['boundary']['execution_authorized'] and not r['boundary']['memory_write'];out['native_p5_preservation']='PASS'
f=parse('Paul regarde Nadia comme une \u00e9toile.');r=project(f);d=[x for x in r['devices'] if x['kind']=='COMPARISON'];assert d
assert all(x['attachment_status']=='UNRESOLVED' and 'compared_group_ref' not in x for x in d)
refs=set(d[0]['compared_group_candidates']);functions={g['function'] for g in f.structural_analysis['groups'] if g['id'] in refs};assert 'SUBJECT' in functions and 'DIRECT_OBJECT' in functions;out['subject_object_candidates']=sorted(functions)
r=project(parse('Cet homme est un lion.'));assert not r['devices'] and r['literal_readings'][0]['status']=='LITERAL_CANDIDATE';out['metaphor_not_invented']='PASS'
r=project(parse('\u00c0 condition que Paul parte.'));e=next(x for x in r['expressions'] if x['text'].casefold()=='\u00e0 condition que');sources=sorted({s['source_id'] for s in e['lexical_evidence']});assert sources==['freedict_fra_eng','thes_fr'];out['real_expression_sources']=sources
r=analyze_verse_form('\u00e9t\u00e9\u2028mer\u0085soir');assert [x['raw'] for x in r['lines']]==['\u00e9t\u00e9','mer','soir'] and r['rhymes']==[] and r['rhyme_scheme'] is None;out['unicode_lines_and_no_fake_sound']='PASS'
a=verify_composition(parse('Paul part. Paul part. Paul part.'),[dict(kind='TOKEN_REPETITION',form='Paul',count=2)]);b=verify_composition(parse('Paul Paul Paul.'),[dict(kind='TOKEN_REPETITION',form='Paul',count=2)]);assert a['verdict']=='PASS' and a['checks'][0]['evidence']['token_count']==3 and b['verdict']=='FAIL' and b['checks'][0]['evidence']['token_count']==1;out['minimum_native_repetition']={'three_native':a['verdict'],'collapsed_native':b['verdict']}
r=project(parse('Le jour et la nuit.'));assert not r['devices'];out['absent_antonyms_not_invented']='PASS'
print(json.dumps({'checks':out,'guard':guard},sort_keys=True))
