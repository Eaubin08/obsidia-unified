"""Evaluate only the written invariants in the frozen transformation reference."""
import csv,json,hashlib,sys
from pathlib import Path
import bootstrap
from brody.linguistic.french_grammar import parse_utterance
from brody.linguistic.communication import project_communication
from brody.linguistic.ir_projection import governable_summary

HERE=Path(__file__).resolve().parent
REF=HERE/"transformations_reference.json"
SEAL=HERE/"TRANSFORMATIONS_SEAL.json"


def hash_file(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def outcome(f, kind, expected):
    a=f.structural_analysis
    groups={g["id"]:g for g in a.get("groups",[])}
    nodes={**groups,**{t["id"]:t for t in a.get("tokens",[])}}
    if kind=="CLAUSES":
        return sum(g["kind"]=="CLAUSE" for g in groups.values())==expected
    if kind=="QUESTION":
        return (a.get("surface_act") in ("interrogative","question") or f.surface_act in ("QUESTION","INTERROGATIVE"))==expected
    if kind=="NEGATION":
        chains=[g["verbal_chain"] for g in sorted(groups.values(),key=lambda g:g["span"])
                if g.get("verbal_chain")]
        return [c.get("negative") for c in chains]==expected
    if kind=="PASSIVE_CANDIDATE":
        return any(f.raw[slice(*candidate["span"])]==expected
                   for g in groups.values()
                   if (candidate:=(g.get("verbal_chain") or {}).get("patient_candidate"))
                   and candidate["selected"] is False)
    if kind.startswith("DECLARED_"):
        context={"source_ref":"frozen_fixture","speaker_ids":["speaker-A"],
                 "receiver_ids":["receiver-B"],"situation":"laboratory utterance"}
        root=project_communication(f,context=context)["contexts"][0]
        role="speaker" if kind=="DECLARED_SPEAKER" else "receiver"
        return root["roles"][role]["refs"]==[expected] and root["situation"]==context["situation"]
    return any(d["relation"]==kind and
               f.raw[slice(*nodes[d["dependent"]]["span"])]==expected
               for d in a.get("dependencies",[]) if d["dependent"] in nodes)


def score():
    assert json.loads(SEAL.read_text())=={"reference":hash_file(REF),"scorer":hash_file(Path(__file__))}
    data=[]
    for row in json.loads(REF.read_text(encoding="utf-8-sig")):
        source=parse_utterance(row["source"],language=row["language"])
        target=parse_utterance(row["target"],language=row.get("target_language",row["language"]))
        frames={"source":source,"target":target}
        checks=[outcome(frames[side],kind,want) for side,kind,want in row["checks"]]
        status="HOLD" if not checks else "PASS" if all(checks) else "PARTIAL" if any(checks) else "FAIL"
        info={}
        for k,f in frames.items():
            a=f.structural_analysis
            s=governable_summary(f)
            info[k]={"p1_edges":len(a.get("dependencies",[])),"native_relations":len(f.relations),
                     "native_units":len(f.units),"ir_units":len(s["units"]),
                     "ir_relations":len(s["relations"]),"p3_embedded":bool(a.get("communication"))}
        data.append([row["id"],row["language"],row["kind"],status,row.get("hold",""),sum(checks),len(checks),
                     json.dumps(row["checks"],ensure_ascii=False),json.dumps(checks),json.dumps(info)])
    with (HERE/"transformations.csv").open("w",encoding="utf8",newline="") as f:
        w=csv.writer(f)
        w.writerow(["id","language","transform","status","hold_reason","matched","expected","checks","outcome","boundary_trace"])
        w.writerows(data)
    print([(r[0],r[3],r[8]) for r in data])


if __name__=="__main__":
    if sys.argv[1]=="seal":
        with SEAL.open("x",encoding="utf8") as f:
            json.dump({"reference":hash_file(REF),"scorer":hash_file(Path(__file__))},f,indent=2)
    else:score()
