"""Exercise V0.25 structures on source-linked propositions in the candidate graph."""
from __future__ import annotations
import json
from pathlib import Path
from worldgraph.runtime import RuntimeEngine

ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/"artifacts"/"v0.25"/"uwg_v025_candidate.sqlite3"
SOURCES={
 "marine_foodweb":"8ff497a0-b929-5290-9716-75c90341b245",
 "citizen_science_foodweb":"6f4eab6b-da9d-5be8-b13e-0ddbf2b9740e",
 "nist_si":"97c5eb62-daf6-5d1b-b5cf-a69385a70c2d",
 "sympy_calculus":"4360bf02-507d-5905-81c4-e0e0667fd849",
}

def linked_propositions(engine,source_id,limit=60):
 rows=engine.store.db.execute("SELECT n.id,n.payload FROM nodes n JOIN edges e ON e.target=n.id WHERE e.source=? AND e.predicate='SOURCE_FOR' AND n.kind='semantic_proposition' ORDER BY n.id LIMIT ?",(source_id,limit)).fetchall()
 result=[]
 for row in rows:
  item=json.loads(row[1])
  if item.get("subject_concept_id") and item.get("object_concept_id"):
   result.append(item["id"])
 return result

def main():
 engine=RuntimeEngine(DB)
 api=engine.public_api
 out={"status":"executed_candidate_operations","source_records":{},"structures":{},"comparisons":[],"summaries":[],"transforms":[],"answers":[],"math_parse":None,"limitations":["Semantic propositions remain source-extracted candidates; their parser status and source provenance are preserved.","Graph mappings are structural only and do not establish scientific equivalence or method transfer.","No independently verified scientific correspondence is claimed."]}
 try:
  for key,source_id in SOURCES.items():
   source=engine.store.get_node(source_id)
   if not source: out["source_records"][key]={"status":"source_not_present","source_id":source_id}; continue
   ids=linked_propositions(engine,source_id,12)
   out["source_records"][key]={"source_id":source_id,"title":source.get("title"),"uri":source.get("uri"),"proposition_candidates_with_two_concept_arguments":len(linked_propositions(engine,source_id,60)),"selected_for_structure":len(ids),"provenance_preserved":True}
   if len(ids)<2: continue
   structure=api.structural("from_propositions",proposition_ids=ids,label=key.replace("_"," "))
   out["structures"][key]={"structure":structure,"invariants":api.structural("invariants",structure_id=structure["id"]),"summary":api.structural("summary_structure",structure_id=structure["id"])}
  comparisons=[]
  requested_pairs=[("citizen_science_foodweb","marine_foodweb"),("sympy_calculus","nist_si"),("sympy_calculus","citizen_science_foodweb")]
  for left_key,right_key in requested_pairs:
    if left_key not in out["structures"] or right_key not in out["structures"]: continue
    a=out["structures"][left_key]["structure"]; b=out["structures"][right_key]["structure"]
    pattern,host=(left_key,right_key) if len(a.get("nodes",[]))<=len(b.get("nodes",[])) else (right_key,left_key)
    result=api.structural("compare_subgraphs",left_id=out["structures"][pattern]["structure"]["id"],right_id=out["structures"][host]["structure"]["id"],preserve_edge_labels=False)
    pair={"pattern":pattern,"host":host,"result":result}
    comparisons.append(pair)
    if result.get("mapping"):
     comparison_payload={"pattern_id":result["pattern_id"],"host_id":result["host_id"],"mapping":result["mapping"],"status":result["status"]}
     pair["summary"]=api.structural("summary_transversal",comparison=comparison_payload)
  out["comparisons"]=comparisons
  if out["structures"]:
   key=next(iter(out["structures"])); structure=out["structures"][key]["structure"]
   ids=structure.get("node_ids",[])
   mapping={node_id:node_id for node_id in ids}
   if len(ids)>1: mapping[ids[0]],mapping[ids[1]]=ids[1],ids[0]
   out["transforms"].append(api.structural("transform",structure_id=structure["id"],mapping=mapping,conditions=["explicit graph relabeling; source predicates and candidate status retained"]))
  for question in ["marine food web network topology clustering path length", "Who Eats Whom global food web citizen science", "what information is known about viscosity"]:
   out["answers"].append(api.structural("answer",question=question,limit=8))
  math_rows=engine.store.db.execute("SELECT n.payload FROM nodes n JOIN edges e ON e.target=n.id WHERE e.source=? AND e.predicate='SOURCE_FOR' AND n.kind='mathematical_expression' ORDER BY n.id LIMIT 20",(SOURCES["sympy_calculus"],)).fetchall()
  attempts=[]
  for row in math_rows:
   item=json.loads(row[0]); expression=item.get("expression") or item.get("formula") or item.get("content")
   if not expression: continue
   try:
    parsed=api.structural("parse_math",expression=str(expression)[:500],conditions=item.get("conditions",[]),units=item.get("units"),domain=item.get("domain"),provenance_ids=[SOURCES["sympy_calculus"]])
    attempts.append({"record_id":item.get("id"),"candidate_expression":str(expression)[:500],"status":"parsed_not_scientifically_validated","result":parsed})
   except (ValueError,SyntaxError) as exc:
    attempts.append({"record_id":item.get("id"),"candidate_expression":str(expression)[:500],"status":"rejected_by_allowlisted_parser","reason":type(exc).__name__})
  out["math_parse"]={"attempts":attempts,"successful_parses":sum(x["status"]=="parsed_not_scientifically_validated" for x in attempts),"interpretation_from_name":False,"arbitrary_code_executed":False}
  output=ROOT/"artifacts"/"v0.25"/"STRUCTURAL_EXERCISES.json"
  output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
  print(json.dumps({"status":out["status"],"sources":len(out["source_records"]),"structures":len(out["structures"]),"comparisons":len(out["comparisons"]),"mapped_comparisons":sum(bool(x["result"].get("mapping")) for x in out["comparisons"]),"outputs":str(output)},ensure_ascii=False))
 finally: engine.close()

if __name__=="__main__": main()
