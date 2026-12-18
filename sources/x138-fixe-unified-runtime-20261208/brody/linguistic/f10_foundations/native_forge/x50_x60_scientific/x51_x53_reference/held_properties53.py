import csv,hashlib,json,sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
REF=HERE/"held_properties_reference.json"
SOURCE=HERE/"transformations_reference.json"
SEAL=HERE/"HELD_PROPERTIES_SEAL.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hashes():
    return {p.name:digest(p) for p in (REF,SOURCE,Path(__file__))}


def score():
    assert json.loads(SEAL.read_text())==hashes()
    import bootstrap
    from app.semantic.lattice.french_grammar import parse_utterance
    from app.semantic.lattice.communication import project_communication
    sources={r["id"]:r for r in json.loads(SOURCE.read_text(encoding="utf-8-sig"))}
    out=[]
    for p in json.loads(REF.read_text(encoding="utf-8-sig")):
        r=sources[p["id"]]
        side=p["side"]
        language=r.get("target_language",r["language"]) if side=="target" else r["language"]
        f=parse_utterance(r[side],language=language)
        g=f.structural_analysis
        k=p["property"]
        if k=="FR_OPEN_MODALITY":
            actual=next((u.modality for u in f.units if u.modality),None)
        elif k=="EN_WRITTEN_MODAL":
            actual=next((c["finite_auxiliary"]["lemma"] for node in g["groups"]
                         if (c:=node.get("verbal_chain")) and c.get("aspect")=="MODAL"),None)
        elif k=="SUBORDINATE_CLAUSE_COUNT":
            actual=sum(node["kind"]=="CLAUSE" for node in g["groups"])
        else:
            communication=project_communication(f)
            start=f.raw.index(p["expected"])
            rid=f"mention:{start}:{start+len(p['expected'])}"
            actual=next((p["expected"] for v in communication["references"] if v["mention_ref"]==rid
                         and v.get("selected_ref") is None and len(v["candidate_refs"])>=2),None)
        out.append([p["id"],side,k,p["expected"],actual,"PASS" if actual==p["expected"] else "FAIL","HOLD"])
    with (HERE/"held_transformation_properties.csv").open("w",encoding="utf8",newline="") as f:
        w=csv.writer(f);w.writerow(["id","side","property","expected","observed","property_status","full_transformation_status"]);w.writerows(out)
    print(out)


if __name__=="__main__":
    if sys.argv[1]=="seal":
        with SEAL.open("x",encoding="utf8") as f:json.dump(hashes(),f)
    else:score()
