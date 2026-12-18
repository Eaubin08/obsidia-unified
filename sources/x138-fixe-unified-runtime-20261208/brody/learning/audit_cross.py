import csv,json,sys
from pathlib import Path
from collections import Counter,defaultdict
D=Path(__file__).resolve().parent
X=D.parent/'x32-isolated'
if sys.argv[1]=='x32':sys.path.insert(0,str(X))
import bootstrap
import scorer
from brody.linguistic import french_grammar
if sys.argv[1] in {"parser", "projection"}:
    import importlib.util
    spec_module = importlib.util.spec_from_file_location("app.semantic.lattice.x32_reference", X/"app/semantic/lattice/french_grammar.py")
    old = importlib.util.module_from_spec(spec_module)
    sys.modules[spec_module.name] = old
    spec_module.loader.exec_module(old)
    if sys.argv[1] == "parser":
        french_grammar._structural_language_projection = old._structural_language_projection
    else:
        old._structural_language_projection = french_grammar._structural_language_projection
        french_grammar.parse_utterance = old.parse_utterance
parse_utterance = french_grammar.parse_utterance
spec=json.loads((X/'cross_reference.json').read_text(encoding='utf8'))
result=[]
for path in sorted((X/'generated/x32').glob('cross*fr.jsonl')):
 for row in map(json.loads,path.open(encoding='utf8')):
  frame=parse_utterance(row['text'])
  a=frame.structural_analysis
  ref=spec[row['id']]
  clauses=sorted((g for g in a['groups'] if g['kind']=='CLAUSE'),key=lambda g:g['span'])
  ownership={g['id']:i for i,g in enumerate(clauses)}
  units={g['predicate_ref']:ownership[g['parent']] for g in a['groups'] if g.get('predicate_ref') and g['function']=='VERBAL_PREDICATE' and g['parent'] in ownership}
  edges={(d['relation'],ownership.get(d['head']),ownership.get(d['dependent'])) for d in a['dependencies'] if d['relation'] in {'COORDINATION','SUBORDINATION'}}
  for r in a['clause_relations']:
   k=r['kind'];s,t=units.get(r['source']),units.get(r['target'])
   if k=='COORDINATES':edges.add(('COORDINATION',s,t))
   if k in {'TEMPORAL_ANCHOR','SUBORDINATES'}:edges.add(('SUBORDINATION',t,s))
  want=set(map(tuple,ref['links']))
  lost=want-edges
  extra=edges-want
  sig=[]
  if any(e[0]=='COORDINATION' for e in lost):sig.append('COORD_MISSING')
  if any(e[0]=='SUBORDINATION' for e in lost):sig.append('SUBORD_MISSING')
  if extra:sig.append('EXTRA_OR_UNRESOLVED_ENDPOINT')
  result.append(dict(id=row['id'],family=row['family'],series=row['series'],text=row['text'],focus=row['tree']['focus_families'],
      status=scorer._composition_check(row,a), signature='+'.join(sig), lost=list(lost),extra=list(extra),
      ambiguities=list(frame.ambiguities),bounds=[g.get('local_span',g['span']) for g in clauses],
      expected=ref['clause_content_spans'],subject_edges=list(scorer._typed_subject_relations(a)),
      features=row['oracle']['features'],tree=row['tree'], connectors=row['tree']['connectors'],
      projected_scopes=a.get('scopes',[]), local_relations=[dict(edge,governor=next((g.get('span') for g in a['groups'] if g['id']==edge['head']),None),
      dependent_extent=next((g.get('span') for g in a['groups'] if g['id']==edge['dependent']),None)) for edge in a['dependencies']],native_relations=a['clause_relations'],
      scope_candidates=[v for v in a.get('alternatives',[]) if v.get('kind')=='PREPOSED_TEMPORAL_SCOPE']))
assert len(result)==900
if sys.argv[1]=='x32':assert sum(r['status'] for r in result)==359
out=D/f'cross_fr_{sys.argv[1]}.jsonl'
out.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in result),encoding='utf8')
print(Counter(r['signature'] for r in result if not r['status']))
print(Counter((r['family'],r['signature']) for r in result if not r['status']))
