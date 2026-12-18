from __future__ import annotations
import csv, hashlib, json, re, sqlite3
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
X45=ROOT/'references'/'x45'
X44=ROOT/'references'/'x44'
DATA=ROOT/'data'/'linguistic_corpus'/'lexicon.db'
NOUNS={'en':'the door','fr':'la porte'}
TOKEN=re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?",re.UNICODE)

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read_jsonl(path):
    with Path(path).open(encoding='utf-8') as f:
        for line in f:
            if line.strip(): yield json.loads(line)
def write_csv(name, rows):
    fields=list(rows[0]) if rows else ['status']
    with (HERE/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def token_spans(text,start=0): return [(start+m.start(),start+m.end(),m.group()) for m in TOKEN.finditer(text)]

def tree_clauses(tree):
    out=[]
    def visit(node):
        for c in node.get('clauses',[]):
            if isinstance(c,dict) and 'subject' in c and 'predicate' in c: out.append(c)
            if isinstance(c,dict) and c.get('clauses'): visit(c)
    visit(tree); return out

exam=json.loads((X45/'EXAM_V2.json').read_text(encoding='utf-8'))
files=sorted((X45/'generated'/'x45r').glob('*.jsonl'))
assert len(files)==126
corpus_sha=sha(DATA)
assert corpus_sha==exam['corpus_sha256']
conn=sqlite3.connect('file:'+DATA.resolve().as_posix()+'?mode=ro&immutable=1',uri=True)
cache={}
def forms(surface,lang,pos):
    key=(surface.casefold(),lang,pos)
    if key not in cache:
        cache[key]=conn.execute('select lemma,number,gender,source_id,morpho_tag from inflections where lower(surface_form)=lower(?) and lang=? and pos=?',(surface,lang,pos)).fetchall()
        if not cache[key] and pos=='adj':
            cache[key]=conn.execute('select lemma,\'\',\'\',source_id,features from lemmas where lower(lemma)=lower(?) and lang=? and pos=?',(surface,lang,pos)).fetchall()
    return cache[key]

def determiner_target(lang,det_class,num,gender):
    if lang=='en': return 'the' if det_class=='DEFINITE' else ('this' if num=='sg' else 'these')
    if det_class=='DEFINITE':
        return ('les' if num=='pl' else ('la' if gender=='fem' else 'le'))
    return ('ces' if num=='pl' else ('cette' if gender=='fem' else 'ce'))

def compile_nominal(row):
    text=row['text']; feats=row.get('oracle',{}).get('features',[]); clauses=tree_clauses(row.get('tree',{}))
    out=[]
    for ix,feat in enumerate(feats):
        if feat.get('noun_kind')!='NP' or not feat.get('subject_span'): continue
        a,b=feat['subject_span']; raw=text[a:b]
        status='COMPLETE_BOUNDED_SUBJECT_NP'; reasons=[]
        if feat.get('subject_text')!=raw: status='HOLD'; reasons.append('AST_SUBJECT_TEXT_SPAN_MISMATCH')
        words=token_spans(raw,a)
        if len(words)<2: status='HOLD'; reasons.append('NP_TOO_SHORT_FOR_DET_HEAD_CONTRACT')
        clause=clauses[ix] if ix<len(clauses) else {}
        subj_ast=clause.get('subject',{})
        if not clause: status='HOLD'; reasons.append('AST_CLAUSE_ALIGNMENT_MISSING')
        num=feat.get('number'); lang=row['language']; noun=words[-1] if words else (a,b,'')
        det=words[0] if words else (a,b,''); mods=words[1:-1] if len(words)>2 else []
        n_analyses=forms(noun[2],lang,'noun')
        n_match=[x for x in n_analyses if x[1]==num]
        gender=''
        if lang=='fr':
            genders=sorted({x[2] for x in n_match if x[2] in ('masc','fem')})
            if len(genders)==1: gender=genders[0]
            else: status='HOLD'; reasons.append('LEXICON_NOUN_GENDER_NOT_UNIQUE_OR_ABSENT')
        if not n_match: status='HOLD'; reasons.append('LEXICON_NOUN_NUMBER_EVIDENCE_MISSING')
        adj_evidence=[]
        for m in mods:
            aa=forms(m[2],lang,'adj')
            if lang=='fr': good=[x for x in aa if x[1]==num and x[2]==gender]
            else: good=aa
            adj_evidence.append({'span':[m[0],m[1]],'surface':m[2],'matching_analyses':len(good),'sources':sorted({x[3] for x in good})})
            if not good: status='HOLD'; reasons.append('LEXICON_ADJECTIVE_AGREEMENT_EVIDENCE_MISSING')
        det_class=subj_ast.get('determiner')
        target=determiner_target(lang,det_class,num,gender) if det_class in ('DEFINITE','DEMONSTRATIVE') and num else ''
        if not target or det[2].casefold()!=target.casefold(): status='HOLD'; reasons.append('AST_DETERMINER_REALIZATION_NOT_PROVEN')
        shape=subj_ast.get('shape','')
        if shape=='BARE' and mods: status='HOLD'; reasons.append('AST_SHAPE_SURFACE_MISMATCH')
        if shape.startswith('MODIFIED_') and len(shape.split('_'))-1 != len(mods): status='HOLD'; reasons.append('AST_MODIFIER_COUNT_SURFACE_MISMATCH')
        clause_span=None
        for cs in row.get('oracle',{}).get('clause_spans',[]):
            if cs.get('subject_span')==[a,b] and cs.get('predicate_head_span')==feat.get('head_span'):
                clause_span=cs;break
        if clause_span is None: status='HOLD'; reasons.append('CLAUSE_ANCHOR_PAIR_MISSING')
        expected={'NP_GROUP':[a,b],'NP_HEAD':[noun[0],noun[1]],'DETERMINER':[det[0],det[1]],
                  'MODIFIERS':[[m[0],m[1]] for m in mods],
                  'SUBJECT_GOVERNOR':feat.get('head_span'),'PASSIVE_PATIENT':feat.get('patient_span') if feat.get('voice')=='PASSIVE' else None,
                  'NO_INTERNAL_COMPLEMENT':True}
        out.append({'case_id':row['id'],'family':row['family'],'language':lang,'series':row['series'],
          'clause_index':ix,'source_text_sha256':hashlib.sha256(text.encode('utf-8')).hexdigest(),
          'np_span':json.dumps([a,b]),'np_text':raw,'head_span':json.dumps([noun[0],noun[1]]),'head_surface':noun[2],
          'determiner_span':json.dumps([det[0],det[1]]),'determiner_surface':det[2],
          'modifier_spans':json.dumps([[m[0],m[1]] for m in mods]),'modifier_surfaces':json.dumps([m[2] for m in mods],ensure_ascii=False),
          'expected_number':num,'expected_gender':gender,'determiner_class':det_class or '',
          'expected_determiner_surface':target,'expected_predicate_span':json.dumps(feat.get('head_span')),
          'clause_anchor':json.dumps(clause_span,ensure_ascii=False),'expected_internal_relations':json.dumps(expected,ensure_ascii=False),
          'forbidden_internal_relations':'all unlicensed edges whose dependent is contained in NP; PP/nominal-complement edges; duplicate head/determiner/modifier edges',
          'lexical_morphology_evidence':json.dumps({'noun_sources':sorted({x[3] for x in n_match}),'noun_analyses':len(n_match),'adjectives':adj_evidence},ensure_ascii=False),
          'oracle_status':status,'hold_reasons':'|'.join(sorted(set(reasons))),
          'oracle_provenance':'X45R independent AST + source spans + immutable lexicon; compiled before parser execution'})
    return out

def compile_arguments(row,dataset):
    text=row['text']; feats=row.get('oracle',{}).get('features',[]); clauses=row.get('oracle',{}).get('clause_spans',[]);out=[]
    for ix,feat in enumerate(feats):
        if feat.get('complement')!='OBJECT' or feat.get('voice')!='ACTIVE': continue
        h=feat.get('head_span')
        limit=clauses[ix+1]['subject_span'][0] if ix+1<len(clauses) else len(text)
        phrase=NOUNS[row['language']]
        matches=list(re.finditer(re.escape(phrase),text[h[1]:limit],re.I)) if h else []
        status='COMPLETE_MONOTRANSITIVE_ROLE_CONTRAST'; reasons=[]
        if len(matches)!=1: status='HOLD';reasons.append('OBJECT_SURFACE_NOT_UNIQUE_IN_AST_CLAUSE_WINDOW')
        obj=[h[1]+matches[0].start(),h[1]+matches[0].end()] if len(matches)==1 else None
        out.append({'case_id':row['id'],'dataset':dataset,'family':row['family'],'language':row['language'],'series':row['series'],
          'clause_index':ix,'source_text_sha256':hashlib.sha256(text.encode('utf-8')).hexdigest(),
          'predicate_span':json.dumps(h),'subject_span':json.dumps(feat.get('subject_span')),
          'clause_window':json.dumps([h[1],limit]) if h else '', 'expected_direct_object_span':json.dumps(obj),
          'expected_role':'DIRECT_OBJECT','forbidden_roles':'INDIRECT_OBJECT|RECIPIENT',
          'expected_complement_class':'OBJECT','recipient_licensed_by_ast':'NO',
          'oracle_status':status,'hold_reasons':'|'.join(reasons),
          'oracle_provenance':'source AST complement=OBJECT plus deterministic object realization; no parser output'})
    return out

nominal=[];args=[];cross=[];case_meta={}
for f in files:
 for row in read_jsonl(f):
    case_meta[row['id']]=row
    nominal.extend(compile_nominal(row))
    args.extend(compile_arguments(row,'X45R'))
    if row['family'].startswith('cross_depth_'):
        roles=[x for x in args if x['case_id']==row['id']]
        nps=[x for x in nominal if x['case_id']==row['id']]
        feats=row['oracle'].get('features',[])
        cross.append({'case_id':row['id'],'language':row['language'],'series':row['series'],'depth':row.get('composition_depth'),
          'tree_signature_sha256':row.get('tree_signature_sha256',''),'active_mechanisms':'|'.join(row['tree'].get('active_mechanisms',[])),
          'clause_count':row['tree'].get('clause_count',len(feats)),'expected_subject_relations':json.dumps(row['oracle'].get('relations',[]),ensure_ascii=False),
          'nominal_contract_rows':len(nps),'nominal_complete_rows':sum(x['oracle_status']=='COMPLETE_BOUNDED_SUBJECT_NP' for x in nps),
          'argument_contract_rows':len(roles),'argument_expected_edges':json.dumps([x['expected_direct_object_span'] for x in roles],ensure_ascii=False),
          'passive_role_expectations':json.dumps([{'patient':x.get('patient_span'),'agent':x.get('agent_span')} for x in feats if x.get('voice')=='PASSIVE'],ensure_ascii=False),
          'required_composition_invariants':'each AST clause anchor remains in its own clause; no cross-clause object/subject attachment; nested AST parentage preserved',
          'missing_independent_dimensions':'exact clause-boundary spans; connector/subordination dependency; exhaustive interaction and alternative sets; PP complement exact spans unless object AST',
          'oracle_status':'PARTIAL_INTERACTION_HOLD','oracle_provenance':'X45R AST-first tree/features; no parser output'})
# historical 600 X44 mono cases
hist=[]
for f in sorted((X44/'generated'/'x44').glob('*.jsonl')):
    for row in read_jsonl(f):
        if row.get('family')=='objects_recipients': hist.extend(compile_arguments(row,'X44_FINAL'))
assert len({r['case_id'] for r in hist})==600, len({r['case_id'] for r in hist}) # 600 cases; four are single-clause questions/statements
args.extend(hist)
assert len(nominal)>0 and len(cross)==1800
write_csv('complete_nominal_oracle.csv',nominal)
write_csv('complete_argument_oracle.csv',args)
write_csv('cross_composition_oracle.csv',cross)
conn.close()
# Seal the generated expectations before any parser execution.
inputs={
 'X45R_EXAM_V2.json':sha(X45/'EXAM_V2.json'),
 'X45R_GENERATED_BUNDLE':exam['bundle_sha256'],
 'X44_EXAM.json':sha(X44/'EXAM.json'),
 'X44_NOMINAL_REFERENCE.json':sha(X44/'nominal_reference.json'),
 'X44_EXTENSION_CASES.csv':sha(X44/'extension_cases.csv'),
 'lexicon.db':corpus_sha,
 'english_grammar.py':sha(ROOT/'app/semantic/lattice/english_grammar.py'),
 'french_grammar.py':sha(ROOT/'app/semantic/lattice/french_grammar.py'),
 'compile_x47_oracles.py':sha(HERE/'compile_x47_oracles.py'),
 'evaluate_x47.py':sha(HERE/'evaluate_x47.py'),
}
outputs={n:sha(HERE/n) for n in ('complete_nominal_oracle.csv','complete_argument_oracle.csv','cross_composition_oracle.csv')}
seal={'schema':'F10-X47-AST-FIRST-ORACLE-SEAL-V1','oracle_compiled_before_parser_execution':True,
 'source_independence':'AST and deterministic surface realization plus immutable lexicon; parser output never imported or read by compiler',
 'inputs_sha256':inputs,'oracle_sha256':outputs,'counts':{'nominal_np_rows':len(nominal),'nominal_complete':sum(r['oracle_status']=='COMPLETE_BOUNDED_SUBJECT_NP' for r in nominal),'nominal_hold':sum(r['oracle_status']!='COMPLETE_BOUNDED_SUBJECT_NP' for r in nominal),'argument_relation_rows':len(args),'argument_historical_x44_rows':len(hist),'argument_hold':sum(r['oracle_status']=='HOLD' for r in args),'cross_composition_cases':len(cross),'cross_interaction_complete':0},
 'scope_limits':'Nominal contract is bounded to AST subject NPs with lexical agreement evidence; argument contract is bounded to active AST OBJECT complement and excludes recipients by AST; cross interaction contract remains partial where complete clause/connector interactions are unannotated.'}
(HERE/'X47_ORACLE_SEAL.json').write_text(json.dumps(seal,indent=2)+'\n',encoding='utf-8')
print(json.dumps(seal['counts'],indent=2))