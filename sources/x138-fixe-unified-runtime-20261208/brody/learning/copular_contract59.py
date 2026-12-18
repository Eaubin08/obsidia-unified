"""Score the same complete copular contract with explicit schema compatibility."""
import copy,csv,hashlib,json,sys
from collections import Counter
from dataclasses import replace
from pathlib import Path
import bootstrap
import scorer
from brody.linguistic.french_grammar import parse_utterance
from replay59 import HERE,X58,records

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def seal():
    output=[]
    for row in records(X58/"generated/x55"):
        if row["language"]!="fr" or row["family"] not in {"conjugation","tense_aspect"}:
            continue
        gold=copy.deepcopy(row)
        effective=False
        for feature in gold["oracle"]["features"]:
            if (feature.get("lemma"),feature.get("complement"))==("etre","PREDICATIVE"):
                # X18 spells the copular lemma without the circumflex.
                # Canonical spelling is independent of the tested projection.
                feature["lemma"]="être"
                effective=True
        if effective:output.append(gold)
    file=HERE/"copular_oracle_reference.json"
    with file.open("x",encoding="utf8") as f:
        json.dump(output,f,ensure_ascii=False)
    with (HERE/"COPULAR_ORACLE_SEAL.json").open("x",encoding="utf8") as f:
        json.dump({"reference":digest(file),"comparison":digest(Path(__file__))},f)


def normalized_frame(frame):
    graph=frame.structural_analysis
    groups={g["id"]:g for g in graph["groups"]}
    edges=[]
    for e in graph["dependencies"]:
        h=groups.get(e["head"],{})
        d=groups.get(e["dependent"],{})
        if (e["relation"]=="SUBJECT_ATTRIBUTE" and
            d.get("function")=="SUBJECT_ATTRIBUTE" and
            (h.get("verbal_chain") or {}).get("voice")=="COPULAR"):
            e={**e,"relation":"PREDICATIVE_COMPLEMENT"}
        edges.append(e)
    return replace(frame,structural_analysis={**graph,"dependencies":edges})


def score():
    file=HERE/"copular_oracle_reference.json"
    assert json.loads((HERE/"COPULAR_ORACLE_SEAL.json").read_text())=={
        "reference":digest(file),"comparison":digest(Path(__file__))}
    original={r["id"]:r for r in records(X58/"generated/x55")}
    rows=[]
    for row in json.loads(file.read_text(encoding="utf8")):
        native=parse_utterance(row["text"],language="fr")
        scorer.parse_utterance=lambda *a,**k:native
        before=scorer._case(original[row["id"]])
        adapter=normalized_frame(native)
        scorer.parse_utterance=lambda *a,**k:adapter
        after=scorer._case(row)
        assert before["subject_predicate"]==after["subject_predicate"]
        rows.append([row["id"],row["family"],before["status"],after["status"],
                    "|".join(k for k,v in after["required_dimensions"].items() if not v)])
    with (HERE/"copular_contract_differential.csv").open("w",encoding="utf8",newline="") as f:
        w=csv.writer(f);w.writerow(["id","family","old_contract","X59_complete_corrected_contract","remaining"]);w.writerows(rows)
    print(Counter((r[1],r[2],r[3]) for r in rows))


if __name__=="__main__":{"seal":seal,"score":score}[sys.argv[1]]()
