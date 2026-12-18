"""Apply the frozen X36/X43 cross-structure contract to X55 ASTs."""
import csv, hashlib, json, sys
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
X36=ROOT/"x36-isolated"
X43=ROOT/"x43-isolated/extension.py"
DATA=HERE/"generated/x55"
OUT=HERE/"evals/x55"
REF=OUT/"CROSS_ORACLE_X55.json"
SEAL=OUT/"CROSS_ORACLE_X55_SEAL.json"
sys.path.insert(0,str(X36))
from cross_oracle import expected,check_boundaries,scope_checks
from cross_roles_v2 import local_checks,COMPLEMENTS
from relations54 import bind,sha

def source_hashes():
    paths=[HERE/"evals/x55/EXAM_X55_FINAL_V3.json", HERE/"generated/x55/GENERATION_MANIFEST.json",
           HERE/"app/semantic/lattice/french_grammar.py", HERE/"app/semantic/lattice/english_grammar.py",
           HERE/"cross55.py", X43, X36/"cross_oracle.py", X36/"cross_roles_v2.py"]
    paths.extend(sorted(DATA.glob("*.jsonl")))
    return {str(path.relative_to(ROOT.parent)):sha(path) for path in paths}

def seal():
    env=bind(X43,{"cross_reference"},{"expected":expected,"COMPLEMENTS":COMPLEMENTS})
    rows=[]
    for path in sorted(DATA.glob("cross_depth*.jsonl")):
        with path.open(encoding="utf8") as stream:
            for row in map(json.loads,stream):
                geo,roles=env["cross_reference"](row)
                rows.append(dict(split="X55_FINAL",row=row,geo=geo,roles=roles))
    assert len(rows)==1800
    assert len({item["row"]["id"] for item in rows})==1800
    with REF.open("x",encoding="utf8") as stream: json.dump(rows,stream,ensure_ascii=False)
    with SEAL.open("x",encoding="utf8") as stream:
        json.dump({"input_hashes":source_hashes(),"reference_sha256":sha(REF),"count":len(rows)},stream,indent=2)
    print(json.dumps({"count":len(rows),"reference_sha256":sha(REF),"inputs":len(source_hashes())}))

def score():
    seal_data=json.loads(SEAL.read_text(encoding="utf8"))
    assert seal_data["input_hashes"]==source_hashes()
    assert seal_data["reference_sha256"]==sha(REF) and seal_data["count"]==1800
    import bootstrap
    import scorer
    from brody.linguistic.french_grammar import parse_utterance
    counts=Counter()
    with (OUT/"cross_relational_scope_x55.csv").open("w",encoding="utf8",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(["cohort","id","family","language","series","subject","complement","aspect","boundaries","hierarchy","polarity","passive_when_present","scope_status","whole_contract"])
        for item in json.loads(REF.read_text(encoding="utf8")):
            row=item["row"]
            frame=parse_utterance(row["text"],language=row["language"]).structural_analysis
            checks=list(local_checks(item["roles"],frame,scorer,row["language"]))
            checks.append(check_boundaries(item["geo"],row["text"],frame))
            polarity,host,passive=scope_checks(item["geo"],row["text"],frame,scorer)
            checks.extend([host if host is not None else scorer._composition_check(row,frame),polarity])
            status="PASS" if all(checks) and passive is not False else "PARTIAL" if any(checks) or passive else "FAIL"
            counts[status]+=1
            writer.writerow(["X55_FINAL",*(row[k] for k in ("id","family","language","series")),*checks,passive,status,"HOLD"])
    print(counts)

if __name__=="__main__":
    {"seal":seal,"score":score}[sys.argv[1]]()
