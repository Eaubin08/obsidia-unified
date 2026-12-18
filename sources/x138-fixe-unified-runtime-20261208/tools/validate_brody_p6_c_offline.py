"""P6-C gate: new transformation tests, then one consolidated P5/P6 run."""
from pathlib import Path
import sys, os, json, hashlib, socket, sqlite3, urllib.request, platform
# Resolve Windows OS metadata before the test sandbox; disable optional readline.
platform.uname();sys.modules["readline"]=None
ROOT=Path(__file__).resolve().parents[1]
TARGETED='--targeted' in sys.argv
P6F='--p6-f' in sys.argv
P6S='--p6-s' in sys.argv
P6H='--p6-h' in sys.argv
P6I='--p6-i' in sys.argv
P6G='--p6-g' in sys.argv or P6S or P6H or P6I
if P6S and (P6F or P6H or P6I or '--p6-g' in sys.argv or TARGETED):
 raise SystemExit('P6-S is the full consolidated P5/P6 validation target; do not combine selectors or --targeted')
if P6H and (P6F or P6S or P6I or '--p6-g' in sys.argv or TARGETED):
 raise SystemExit('P6-H is the full consolidated P5/P6/H validation target; do not combine selectors or --targeted')
if P6I and (P6F or P6S or P6H or '--p6-g' in sys.argv or TARGETED):
 raise SystemExit('P6-I is the full consolidated P5/P6/I validation target; do not combine selectors or --targeted')
if P6F and P6G:raise SystemExit('Choose exactly one isolated evidence target: --p6-f or --p6-g')
EVIDENCE_ROOT=ROOT/'docs/evidence'/('p6_i_20261106' if P6I else
 ('p6_h_20261106' if P6H else
 ('p6_stabilization_20261106' if P6S else
 ('p6_g_local_20261106' if P6G else
 ('p6_f_local_20261105' if P6F else 'p6_c_20261105')))))
OUT=EVIDENCE_ROOT/('consolidated' if P6S or P6H or P6I else ('targeted' if TARGETED else 'combined'))
OUT.mkdir(parents=True,exist_ok=True)
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT));os.chdir(ROOT)
os.environ['PYTEST_DISABLE_PLUGIN_AUTOLOAD']='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
os.environ['TMP']=str(OUT);os.environ['TEMP']=str(OUT)
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for block in iter(lambda:f.read(8*1024*1024),b''):h.update(block)
 return h.hexdigest()
pinpath=ROOT/'data/linguistic_corpus/PRE_REASONING_CORPUS_PIN_V1.json'
pin=json.loads(pinpath.read_text(encoding='utf-8'))
DB=ROOT/pin['database_path']
critical_paths=[DB,pinpath,pinpath.parent/'MANIFEST.json',pinpath.parent/'DOWNLOAD_MANIFEST.json',pinpath.parent/'INGESTION_REPORT.json']
critical_before={str(p.relative_to(ROOT)):sha(p) for p in critical_paths}
p6c_results=ROOT/'docs/evidence/p6_c_20261105/combined/results.xml'
p6c_results_before=sha(p6c_results) if p6c_results.is_file() else None
p6f_preserved_paths=[ROOT/'docs/evidence/p6_f_local_20261105/combined/results.xml',
 ROOT/'docs/evidence/p6_f_local_20261105/combined/notation_inventory.json',
 ROOT/'docs/evidence/p6_f_local_20261105/checkpoint.json']
p6f_preserved_before={str(p.relative_to(ROOT)):sha(p) if p.is_file() else None
 for p in p6f_preserved_paths}
p6h_preserved_paths=[ROOT/'docs/BRODY_P6_H_VERSIFICATION_AND_EXPRESSIVE_INTEGRATION_20261106.md',
 ROOT/'docs/evidence/p6_h_20261106/prebuild_checkpoint.json',
 ROOT/'docs/evidence/p6_h_20261106/postbuild_checkpoint.json',
 ROOT/'docs/evidence/p6_h_20261106/consolidated/summary.json',
 ROOT/'docs/evidence/p6_h_20261106/consolidated/results.xml']
p6h_preserved_before={str(p.relative_to(ROOT)):sha(p) if p.is_file() else None
 for p in p6h_preserved_paths}
if not DB.exists():raise SystemExit('HOLD: restore the exact pinned linguistic corpus; see docs/REPRISE_PC_FIXE_P5_20261105.md')
if sha(DB)!=pin['database_sha256']:raise SystemExit('HOLD: CORPUS_HASH_MISMATCH')
for filename,key in [('MANIFEST.json','manifest_sha256'),('INGESTION_REPORT.json','ingestion_report_sha256')]:
 if sha(pinpath.parent/filename)!=pin[key]:raise SystemExit('HOLD: CORPUS_METADATA_MISMATCH: '+filename)
guard=dict(network_attempts=0,subprocess_attempts=0,write_outside_artifacts_attempts=0,private_session_read_attempts=0,sqlite_readonly_connections=0)
def denied(*args,**kw):
 guard['network_attempts']+=1;raise RuntimeError('OFFLINE_NETWORK_FORBIDDEN')
socket.create_connection=denied;socket.socket.connect=denied;urllib.request.urlopen=denied
connect=sqlite3.connect
def readonly(db,*args,**kw):
 raw=str(db)
 allowed_uri=DB.resolve().as_uri()+'?mode=ro'
 if raw==allowed_uri:path=DB.resolve()
 elif raw.startswith('file:'):raise RuntimeError('UNAPPROVED_SQLITE_URI')
 else:path=Path(raw).resolve()
 if path!=DB.resolve():raise RuntimeError('UNAPPROVED_SQLITE_SOURCE')
 kw.pop('uri',None);c=connect(path.as_uri()+'?mode=ro',*args,uri=True,**kw)
 c.execute('PRAGMA query_only=ON');guard['sqlite_readonly_connections']+=1;return c
sqlite3.connect=readonly
def audit(event,args):
 if event=='socket.connect':denied()
 if event=='subprocess.Popen':
  guard['subprocess_attempts']+=1;raise RuntimeError('OFFLINE_SUBPROCESS_FORBIDDEN')
 if event=='sqlite3.connect' and 'mode=ro' not in str(args[0]):raise RuntimeError('WRITABLE_SQLITE_FORBIDDEN')
 if event!='open':return
 raw,mode,flags=args
 if not isinstance(raw,(str,bytes)):return
 if os.fsdecode(raw).upper() in {'NUL',r'\\.\NUL'}:return
 path=Path(os.fsdecode(raw)).resolve();lower=path.as_posix().lower()
 if path.name.upper() in {'SESSION_LEDGER.JSONL','SESSION_INDEX.JSON'} or '/_local_audits/brody_sessions/' in lower:
  guard['private_session_read_attempts']+=1;raise RuntimeError('PRIVATE_SESSION_ACCESS_FORBIDDEN')
 writing=(isinstance(mode,str) and any(c in mode for c in 'wax+')) or (flags is not None and flags & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))
 if writing and not path.is_relative_to(OUT.resolve()):
  guard['write_outside_artifacts_attempts']+=1;raise RuntimeError('WRITE_OUTSIDE_TEST_ARTIFACTS')
sys.addaudithook(audit)
try:
 # Exercise the exact native readonly URI and lexical cold path before pytest.
 with sqlite3.connect(DB.resolve().as_uri()+'?mode=ro') as uri_probe:
  assert uri_probe.execute('PRAGMA query_only').fetchone()[0]==1
 from app.semantic.lattice.french_grammar import parse_utterance
 cold_frame=parse_utterance("Avoir un œil d'aigle.")
 assert cold_frame.raw=="Avoir un œil d'aigle."
 (OUT/'cold_path.json').write_text(json.dumps(dict(exact_readonly_uri='PASS',
  native_lexical_cold_path='PASS')),encoding='utf-8')
 import pytest
 selected=['tests/test_p6_corpus_recovery.py','tests/test_p6_e_freedict_phonetics.py']
 if P6F or P6G:
  selected+=['tests/test_p6_f_phonetic_notation.py']
 if P6G:
  selected+=['tests/test_p6_g_phonetic_prosody.py']
 if P6H:
  selected+=['tests/test_p6_h_versification.py']
 if P6I:
  selected+=['tests/test_p6_h_versification.py','tests/test_p6_i_lexical_grounding.py']
 if not TARGETED:
  selected+=['tests/test_p6_resource_reconciliation.py','tests/test_language_expressive_structures.py','tests/test_language_meaning_modifiers.py','tests/test_p5_required_capabilities.py','tests/test_p5_four_blockers_diff.py']
 code=pytest.main(['-q','-p','no:cacheprovider','--tb=short','--basetemp',str(OUT/'temp'),'--junitxml',str(OUT/'results.xml')]+selected)
 if P6F:
  from app.semantic.lattice.freedict_phonetics import (
   build_freedict_notation_inventory, extract_freedict_pronunciations)
  source=next(item for item in json.loads((ROOT/'data/linguistic_corpus/DOWNLOAD_MANIFEST.json').read_text(encoding='utf-8'))
              if item['id']=='freedict_fra_eng')
  tei=ROOT/'docs/evidence/p6_e_local_20261105/source/freedict_fra_eng.tei'
  extraction=extract_freedict_pronunciations(tei,source)
  inventory=build_freedict_notation_inventory(extraction)
  (OUT/'notation_inventory.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2),encoding='utf-8')
  if (p6c_results_before is not None and
      sha(p6c_results)!=p6c_results_before):
   raise RuntimeError('P6_C_EVIDENCE_MUTATION')
  p6c_results_after=sha(p6c_results) if p6c_results.is_file() else None
  (OUT/'p6c_evidence_integrity.json').write_text(json.dumps(dict(
   path=str(p6c_results.relative_to(ROOT)),baseline_present=p6c_results_before is not None,
   sha256_before=p6c_results_before,sha256_after=p6c_results_after,
   unchanged=(p6c_results_before==p6c_results_after if p6c_results_before is not None else None)),indent=2),encoding='utf-8')
 if P6G:
  p6f_preserved_after={str(p.relative_to(ROOT)):sha(p) if p.is_file() else None
   for p in p6f_preserved_paths}
  if p6f_preserved_before!=p6f_preserved_after:
   raise RuntimeError('P6_F_EVIDENCE_MUTATION')
  (OUT/'p6f_evidence_integrity.json').write_text(json.dumps(dict(
   before=p6f_preserved_before,after=p6f_preserved_after,unchanged=True),indent=2),encoding='utf-8')
 if P6I:
  p6h_preserved_after={str(p.relative_to(ROOT)):sha(p) if p.is_file() else None
   for p in p6h_preserved_paths}
  if p6h_preserved_before!=p6h_preserved_after:
   raise RuntimeError('P6_H_EVIDENCE_MUTATION')
  (OUT/'p6h_evidence_integrity.json').write_text(json.dumps(dict(
   before=p6h_preserved_before,after=p6h_preserved_after,unchanged=True),indent=2),encoding='utf-8')
 from app.semantic.lattice.french_grammar import parse_utterance
 from app.semantic.lattice.expressive_structures import project_expressive_structures, verify_composition
 examples={text:project_expressive_structures(parse_utterance(text)) for text in [
  'Ses yeux brillent comme des étoiles.', 'Les lanternes brillent comme des soleils.',
  'Cet homme est un lion.', 'Le vent murmure dans les arbres.',
  "Je t'ai attendu une éternité.", "Ce n'est pas mauvais.", 'Une obscure clarté.',
  'Le jour et la nuit.', 'À condition que Paul parte.', 'Boire un verre.',
  'Paul part.\nPaul part.', 'Les poules du couvent\nLes hommes couvent',
  "Avoir un œil d'aigle.", "Avoir un petit œil d'aigle."]}
 (OUT/'examples.json').write_text(json.dumps(examples,ensure_ascii=False,indent=2),encoding='utf-8')
 constraints=verify_composition(parse_utterance('Paul part.\nPaul part.'),[
  dict(kind='LINE_COUNT',count=2),dict(kind='TOKEN_REPETITION',form='Paul',count=2),
  dict(kind='RHYME_SCHEME',scheme='AA'),dict(kind='METER',count=12)])
 (OUT/'composition.json').write_text(json.dumps(constraints,ensure_ascii=False,indent=2),encoding='utf-8')
 from app.semantic.lattice.corpus_recovery import recover_stored_lexicon
 recovered=dict(english=recover_stored_lexicon(['break','run'],language='en'),
                french=recover_stored_lexicon(['aigle','lion']))
 (OUT/'recovered_stored_records.json').write_text(json.dumps(recovered,ensure_ascii=False,indent=2),encoding='utf-8')
 # Inspect only exact locations already declared by current/portable manifests.
 locations=[]
 for item in json.loads((ROOT/'data/linguistic_corpus/DOWNLOAD_MANIFEST.json').read_text(encoding='utf-8')):
  candidates=[ROOT/'_external_sources/lexicon/raw'/item['filename'],ROOT/item['filename'],ROOT/'data/linguistic_corpus'/item['filename']]
  if item.get('local_path'):candidates.append(Path(item['local_path']))
  observations=[dict(path=str(p),present=p.is_file(),sha256=sha(p) if p.is_file() else None) for p in candidates]
  verified=any(o['sha256']==item['sha256'] for o in observations)
  locations.append(dict(id=item['id'],expected_sha256=item['sha256'],license=item['license'],
   reference_status='SOURCE_REFERENCED_ONLY',local_status='SOURCE_PRESENT' if verified else
    'SOURCE_UNVERIFIED' if any(o['present'] for o in observations) else 'SOURCE_MISSING',observations=observations))
 (OUT/'source_availability.json').write_text(json.dumps(locations,ensure_ascii=False,indent=2),encoding='utf-8')
 with sqlite3.connect(str(DB)) as db:
  schema=db.execute("select name,sql from sqlite_master where type='table'").fetchall()
  antonyms=db.execute("select count(*) from senses where antonyms is not null and antonyms not in ('[]','')").fetchone()[0]
  multiword=db.execute("select count(*) from senses where lang='fr' and instr(lemma,' ')>0").fetchone()[0]
  labeled=db.execute("select count(*) from senses where source_id='xmlittre_fr' and instr(definition,'Fig.')>0").fetchone()[0]
  source_rows=db.execute('select id,version,license,checksum,lemmas_count,forms_count,senses_count from sources').fetchall()
 downloads=json.loads((ROOT/'data/linguistic_corpus/DOWNLOAD_MANIFEST.json').read_text(encoding='utf-8'))
 raw_files=[dict(id=d['id'],filename=d['filename'],declared_sha256=d['sha256'],
  local_present=(ROOT/'_external_sources/lexicon/raw'/d['filename']).is_file()) for d in downloads]
 (OUT/'resources.json').write_text(json.dumps(dict(database_sha256=sha(DB),schema=schema,
  nonempty_antonym_rows=antonyms,french_multiword_sense_rows=multiword,
  phonetic_columns_available=False,phonetic_analysis='PHONETIC_UNRESOLVED',
  raw_resource_directory_present=(ROOT/'_external_sources/lexicon/raw').exists(),
  labeled_figurative_rows=labeled,source_registry=source_rows,declared_raw_files=raw_files,
  ingestion_script_sha256=sha(ROOT/'scripts/build_linguistic_corpus.py')),
  ensure_ascii=False,indent=2),encoding='utf-8')
finally:
 critical_after={str(p.relative_to(ROOT)):sha(p) for p in critical_paths}
 (OUT/'critical_integrity.json').write_text(json.dumps(dict(before=critical_before,after=critical_after,
  unchanged=critical_before==critical_after),indent=2),encoding='utf-8')
 if critical_before!=critical_after:raise RuntimeError('P6_C_CRITICAL_CORPUS_MUTATION')
 origins={}
 for name,module in list(sys.modules.items()):
  if name.split('.')[0] not in {'app','periphery','tests'}:continue
  file=getattr(module,'__file__',None)
  if file:
   path=Path(file).resolve()
   if not path.is_relative_to(ROOT):raise RuntimeError('IMPORT_OUTSIDE_CLONE: '+name)
   origins[name]=str(path.relative_to(ROOT))
 (OUT/'import_origins.json').write_text(json.dumps(origins,indent=2),encoding='utf-8')
 (OUT/'guard.json').write_text(json.dumps(guard,indent=2),encoding='utf-8')
raise SystemExit(code)
