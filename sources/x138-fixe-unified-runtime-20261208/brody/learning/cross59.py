"""Reapply the published X36/X43 clause-local cross contract."""
import csv,json,sys
from collections import Counter
from relations59 import HERE,ROOT,SETS,bind,sha

X36=ROOT/"x36-isolated"
X43=ROOT/"x43-isolated/extension.py"
REF=HERE/"CROSS_ORACLE.json"
SEAL=HERE/"CROSS_ORACLE_SEAL.json"
sys.path.append(str(X36))
from cross_oracle import expected,check_boundaries,scope_checks
from cross_roles_v2 import local_checks,COMPLEMENTS


def hashes():
    return {p.name:sha(p) for p in (REF,HERE/"FINAL_SEAL.json",HERE/"cross59.py",
                                   X43,X36/"cross_oracle.py",X36/"cross_roles_v2.py")}


def seal():
    env=bind(X43,{"cross_reference"},{"expected":expected,"COMPLEMENTS":COMPLEMENTS})
    out=[]
    for split,root in SETS.items():
        for p in sorted(root.glob("cross_depth*.jsonl")):
            with p.open(encoding="utf8") as f:
                for row in map(json.loads,f):
                    geo,roles=env["cross_reference"](row)
                    out.append(dict(split=split,row=row,geo=geo,roles=roles))
    assert len(out)==3600
    with REF.open("x",encoding="utf8") as f:json.dump(out,f,ensure_ascii=False)
    with SEAL.open("x",encoding="utf8") as f:json.dump(hashes(),f)


def score():
    assert json.loads(SEAL.read_text())==hashes()
    import bootstrap
    import scorer
    from brody.linguistic.french_grammar import parse_utterance
    counts=Counter()
    with (HERE/"cross_relational_scope.csv").open("w",encoding="utf8",newline="") as f:
        w=csv.writer(f)
        w.writerow(["cohort","id","family","language","series","subject","complement","aspect","boundaries",
                    "hierarchy","polarity","passive_when_present","scope_status","whole_contract"])
        for item in json.loads(REF.read_text(encoding="utf8")):
            row=item["row"]
            frame=parse_utterance(row["text"],language=row["language"]).structural_analysis
            checks=list(local_checks(item["roles"],frame,scorer,row["language"]))
            checks.append(check_boundaries(item["geo"],row["text"],frame))
            polarity,host,passive=scope_checks(item["geo"],row["text"],frame,scorer)
            checks.extend([host if host is not None else scorer._composition_check(row,frame),polarity])
            status="PASS" if all(checks) and passive is not False else "PARTIAL" if any(checks) or passive else "FAIL"
            counts[item["split"],status]+=1
            w.writerow([item["split"],*(row[k] for k in ("id","family","language","series")),
                        *checks,passive,status,"HOLD"])
    print(counts)


if __name__=="__main__":
    {"seal":seal,"score":score}[sys.argv[1]]()
