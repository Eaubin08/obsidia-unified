"""Independent crossed extension, using the X70 construction grammar."""
from collections import Counter
import hashlib,json,random,sqlite3,sys
from itertools import product
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
X70=ROOT/"x70-isolated"
sys.path.append(str(X70))
from compile70 import sha, annotate, rows
import compile69
from scenes71 import scene,validate_scene

EXAM=HERE/"X71_CROSSED_EXAM.jsonl"
SEAL=HERE/"X71_CROSSED_SEAL.json"


def main():
    db=Path(json.loads((ROOT/"x64-isolated/evals/x64/X64_MANIFEST.json").read_text())["pinned_corpus"]["path"])
    assert sha(db)=="a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd"
    historical=[p for p in ROOT.glob("x*-isolated/generated/*/cross_depth*.jsonl") if p.parts[-4]!="x71-isolated"]
    historical.extend(ROOT/x for x in ("x70-isolated/X70_COMPLETE_EXAM.jsonl","x69-isolated/X69_COMPLETE_EXAM.jsonl",
                                      "x69-isolated/protocol_v1/X69_COMPLETE_EXAM.jsonl"))
    # Including the independently generated local individual surfaces
    # prevents overlap between individual and crossed X71 sections.
    historical.extend(sorted((HERE/"generated/x71").glob("series*.jsonl")))
    seen={r["text"].casefold() for p in historical for r in rows(p)}
    seeds=(971151,971152,971153)
    out=[]
    with sqlite3.connect(db.as_uri()+"?mode=ro&immutable=1",uri=True) as conn:
        for series,seed in enumerate(seeds,1):
            rng=random.Random(seed)
            for lang,d in product(("fr","en"),(2,3,4)):
                n=0
                while n<100:
                    r=compile69.make_case(lang,d,series,n+1,rng)
                    if r["text"].casefold() in seen:
                        continue
                    compile69.verify(r)
                    annotate(r,conn)
                    r["id"]=f"X71-CROSS-{lang}-D{d}-S{series}-{n+1:03}"
                    r["context"]=scene(lang,rng,("unique","ambiguous","open","no_inventory")[n%4])
                    validate_scene(r["context"])
                    r["provenance"]["context"]="X71 independently specified discourse scope and entity profiles"
                    out.append(r);seen.add(r["text"].casefold());n+=1
    assert len(out)==1800
    with EXAM.open("x",encoding="utf8") as f:
        for r in out:f.write(json.dumps(r,ensure_ascii=False)+"\n")
    with SEAL.open("x",encoding="utf8") as f:
        sources=(EXAM,Path(__file__),HERE/"scenes71.py",X70/"compile70.py",ROOT/"x69-isolated/compile69.py")
        json.dump(dict(seeds=seeds,cases=1800,historical_files=len(historical),overlap=0,
            context_count=len({json.dumps(r["context"],sort_keys=True) for r in out}),
            files={p.relative_to(ROOT).as_posix():sha(p) for p in sources}),f,indent=2)
    print("crossed unique contexts",len({json.dumps(r["context"],sort_keys=True) for r in out}))


if __name__=="__main__":
    main()
