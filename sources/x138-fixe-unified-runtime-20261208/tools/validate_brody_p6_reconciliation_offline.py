"""P6 reconciliation gate. --targeted runs only the new tests; default P5/P6."""
from pathlib import Path
import sys, os, json, hashlib, socket, sqlite3, urllib.request, platform
# Resolve Windows OS metadata before the test sandbox; disable optional readline.
platform.uname();sys.modules["readline"]=None
ROOT=Path(__file__).resolve().parents[1]
TARGETED='--targeted' in sys.argv
OUT=ROOT/'docs/evidence/p6_reconciliation_20261105'/('targeted' if TARGETED else 'combined')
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
 selected=['tests/test_p6_resource_reconciliation.py']
 if not TARGETED:
  selected+=['tests/test_language_expressive_structures.py','tests/test_language_meaning_modifiers.py','tests/test_p5_required_capabilities.py','tests/test_p5_four_blockers_diff.py']
 code=pytest.main(['-q','-p','no:cacheprovider','--tb=short','--basetemp',str(OUT/'temp'),'--junitxml',str(OUT/'results.xml')]+selected)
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
