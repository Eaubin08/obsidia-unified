"""Compile bounded nominal and argument oracles from ASTs and the immutable corpus."""
import ast,csv,hashlib,json,re,sqlite3,sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
SOURCE=ROOT.parent/"obsidia-brody-f10x49-isolated-20261123"
X48=SOURCE/"evals/x48"
REF=HERE/"RELATIONAL_ORACLE.json"
SEAL=HERE/"RELATIONAL_ORACLE_SEAL.json"
SETS={"X52":ROOT/"x52-isolated/generated/x52","FINAL":HERE/"generated/x53"}


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def bind(path,names,env):
    body=ast.parse(path.read_text(encoding="utf-8-sig")).body
    defs=[f for f in body if isinstance(f,ast.FunctionDef) and f.name in names]
    assert {f.name for f in defs}==names
    exec(compile(ast.Module(body=defs,type_ignores=[]),str(path),"exec"),env)
    return env


def seal():
    data=SOURCE/"data/linguistic_corpus/lexicon.db"
    assert sha(data)=="a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd"
    compiler=X48/"compile_x47_oracles.py"
    with sqlite3.connect(data.resolve().as_uri()+"?mode=ro&immutable=1",uri=True) as connection:
        env=bind(compiler,{"compile_nominal","compile_arguments","token_spans","tree_clauses","forms","determiner_target"},
                 {"conn":connection,"cache":{},"hashlib":hashlib,"json":json,"re":re,
                  "NOUNS":{"en":"the door","fr":"la porte"},
                  "TOKEN":re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?",re.UNICODE)})
        cases=[]
        for cohort,folder in SETS.items():
            for path in sorted(folder.glob("*.jsonl")):
                with path.open(encoding="utf8") as stream:
                    for row in map(json.loads,stream):
                        if row["family"] not in {"noun_groups","objects_recipients"}:
                            continue
                        features=row["oracle"]["features"]
                        if row["family"]=="objects_recipients":
                            oracle=env["compile_arguments"](row,cohort)
                            complete=(bool(features) and len(oracle)==len(features) and
                                      all(o["oracle_status"]=="COMPLETE_MONOTRANSITIVE_ROLE_CONTRAST" for o in oracle))
                            name="MONOTRANSITIVE_WRITTEN_ROLES"
                        else:
                            oracle=env["compile_nominal"](row)
                            complete=(bool(features) and len(oracle)==len(features) and
                                      all(o["oracle_status"]=="COMPLETE_BOUNDED_SUBJECT_NP" for o in oracle))
                            name="BOUNDED_SUBJECT_NP"
                        cases.append(dict(row={k:row[k] for k in ("id","text","family","language","series")},
                                          cohort=cohort,complete=complete,contract=name,oracle=oracle))
    assert len(cases)==2400
    with REF.open("x",encoding="utf8") as f:
        json.dump(cases,f,ensure_ascii=False)
    files=[REF,HERE/"relations53.py",HERE/"EXAM.json",ROOT/"x52-isolated/EXAM.json",
           compiler,X48/"evaluate_x48.py",X48/"x48_source_provenance.py",X48/"x48_relation_candidates.py"]
    with SEAL.open("x",encoding="utf8") as f:
        json.dump({str(p.relative_to(ROOT.parent)):sha(p) for p in files},f,indent=2)
    print("sealed",Counter((c["cohort"],c["contract"],c["complete"]) for c in cases))


def score():
    for p,d in json.loads(SEAL.read_text(encoding="utf8")).items():
        assert sha(ROOT.parent/p)==d,p
    import bootstrap
    import scorer
    from app.semantic.lattice.french_grammar import parse_utterance
    sys.path.insert(0,str(X48))
    from x48_source_provenance import validate_source_bound_clause,construction_rule_state
    from x48_relation_candidates import predicate_anchor_candidates,passive_patient_candidate
    env=bind(X48/"evaluate_x48.py",{"eval_np","eval_args","idx","node_span","matching_analyses","spans"},
             dict(json=json,Counter=Counter,scorer=scorer,validate_source_bound_clause=validate_source_bound_clause,
                  construction_rule_state=construction_rule_state,predicate_anchor_candidates=predicate_anchor_candidates,
                  passive_patient_candidate=passive_patient_candidate))
    counts=Counter()
    rows=[]
    for item in json.loads(REF.read_text(encoding="utf8")):
        r=item["row"]
        oracle=item["oracle"]
        evidence="|".join(sorted({o["hold_reasons"] for o in oracle if o["hold_reasons"]}))
        tp=fp=fn=""
        if not item["complete"]:
            status="HOLD"
            evidence=evidence or "INCOMPLETE_CLAUSE_COVERAGE"
        else:
            frame=parse_utterance(r["text"],language=r["language"])
            if item["contract"]=="MONOTRANSITIVE_WRITTEN_ROLES":
                obs=env["eval_args"](oracle,frame)
                status=obs["status"]
                tp,fp,fn=(obs[k] for k in ("tp","fp","fn"))
                evidence=obs["errors"]
            else:
                results=[env["eval_np"](o,frame,r["text"]) for o in oracle]
                vals=[x["status"] for x in results]
                status=("PASS" if all(v=="PASS" for v in vals) else "HOLD" if "HOLD" in vals else
                        "PARTIAL" if any(v in {"PASS","PARTIAL"} for v in vals) else "FAIL")
        counts[item["cohort"],item["contract"],status]+=1
        rows.append([r["id"],item["cohort"],r["family"],r["language"],r["series"],item["contract"],status,
                     tp,fp,fn,evidence])
    with (HERE/"oracle_extension_cases.csv").open("w",encoding="utf8",newline="") as f:
        w=csv.writer(f);w.writerow(["id","cohort","family","language","series","scope","status","tp","fp","fn","cause"]);w.writerows(rows)
    print(counts)


if __name__=="__main__":
    {"seal":seal,"score":score}[sys.argv[1]]()
