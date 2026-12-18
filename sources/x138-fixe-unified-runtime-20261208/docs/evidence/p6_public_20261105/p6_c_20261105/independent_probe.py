"""Independent P6-C reviewer script; run via stdin from clone root."""
import sys,os,json,sqlite3,hashlib
from pathlib import Path
from copy import deepcopy
sys.dont_write_bytecode=True
ROOT=Path.cwd();DB=(ROOT/'data/linguistic_corpus/lexicon.db').resolve();connect=sqlite3.connect
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as stream:
  for block in iter(lambda:stream.read(8*1024*1024),b''):h.update(block)
 return h.hexdigest()
critical=[DB]+[DB.parent/n for n in ['PRE_REASONING_CORPUS_PIN_V1.json','MANIFEST.json','DOWNLOAD_MANIFEST.json','INGESTION_REPORT.json']]
before={p.name:sha(p) for p in critical}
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
from app.semantic.lattice.corpus_recovery import recover_stored_lexicon as recover
from app.semantic.lattice.lexical_corpus import get_senses_and_synonyms as legacy
from app.semantic.lattice.french_grammar import parse_utterance as parse
from app.semantic.lattice.meaning_modifiers import project_meaning_modifiers
from app.semantic.lattice.expressive_structures import project_expressive_structures as project
out={}
result=recover(['run','break','run'],language='en')
assert result['request']==dict(lemmas=['break','run'],language='en')
with sqlite3.connect(str(DB)) as conn:
 conn.row_factory=sqlite3.Row
 raw=[dict(r) for r in conn.execute('SELECT * FROM senses WHERE lang=? AND lemma IN (?,?) ORDER BY id',('en','break','run'))]
assert len(raw)==132 and len(result['records'])==132
for row,recovered in zip(raw,result['records']):
 assert all(recovered[k]==v for k,v in row.items())
 assert recovered['definition_scope']=='STORED_TEXT_NOT_RECOVERED_ORIGINAL'
 assert recovered['synonyms_members']==json.loads(row['synonyms'])
 assert recovered['antonyms_members']==json.loads(row['antonyms'])
counts={lemma:sum(r['lemma']==lemma for r in result['records']) for lemma in ['break','run']}
assert counts=={'break':75,'run':57}
assert len(legacy('break','en'))==len(legacy('run','en'))==20
out['complete_exact_persisted_rows']=dict(recovered=counts,legacy_each=20,raw_fields_exact=True)
records={r['id']:r for r in result['records']}
assert result['relations']
for edge in result['relations']:
 row=records[edge['stored_row_id']]
 assert edge['kind']=='SYNSET_MEMBERSHIP' and edge['attestation_scope']=='PINNED_CORPUS_STORED_LIST'
 assert edge['source']['id']==row['sense_id'] and edge['source']['version']==row['source']['version']
 assert edge['source']['source_sha256']==row['source']['checksum'] and edge['source']['language']=='en'
 assert edge['target']['lemma']==row['synonyms_members'][edge['member_index']]
 assert edge['direction']=='SOURCE_NODE_TO_STORED_LIST_MEMBER'
 assert edge['record_sha256']==digest(row)
out['stored_membership_provenance']='PASS'
copy=deepcopy(result);claimed=copy.pop('sha256');assert digest(copy)==claimed
assert result==recover(['break','run'],language='en')
assert not result['provenance']['original_archives_authenticated'] and result['readonly'] and not result['allowed_to_decide']
out['reproducible_dossier_not_original_source']='PASS'
frame=parse('break');snapshot=deepcopy(frame);p5=project_meaning_modifiers(frame);ordinary=project(frame)
enriched=project(frame,include_stored_lexicon=True,lexical_language='en')
assert frame==snapshot and enriched['native_meaning']==p5
assert len(enriched['stored_lexical_recovery']['records'])==75
assert 'stored_lexical_recovery' not in ordinary
without={k:v for k,v in enriched.items() if k not in {'stored_lexical_recovery','lexical_evidence_categories'}}
assert without==ordinary
assert not enriched['boundary']['memory_write'] and not enriched['boundary']['execution_authorized']
assert enriched['lexical_evidence_categories']['contextual_interpretation']=='UNRESOLVED'
out['optional_projection_only']='PASS'
for args in [dict(lemmas=[' break'],language='en'),dict(lemmas=['break'],language='xx'),dict(lemmas='break',language='en')]:
 try:recover(**args)
 except ValueError:pass
 else:raise AssertionError('INVALID_REQUEST_ACCEPTED')
out['invalid_request_rejected']='PASS'
after={p.name:sha(p) for p in critical};assert before==after
out['critical_inputs_unchanged']='PASS'
print(json.dumps(dict(checks=out,dossier_sha256=claimed,guard=guard),sort_keys=True))
