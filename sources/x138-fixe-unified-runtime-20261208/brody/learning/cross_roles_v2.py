"""Independent crossed complement and aspect expectations for the X36 realizer."""
import csv
import hashlib
import json
import sys
from collections import Counter,defaultdict
from pathlib import Path

from cross_oracle import HERE, GOLD, rows, check_boundaries, scope_checks

FILE=HERE/"cross_roles_reference_v2.json"
COMPLEMENTS={"fr":{"OBJECT":"la porte","PP":"près de la porte"},
             "en":{"OBJECT":"the door","PP":"near the door"}}


def expected():
    geometry=json.loads(GOLD.read_text(encoding="utf8"))
    out={}
    for row in rows():
        text,language=row["text"],row["language"]
        ref=geometry[row["id"]]
        clauses=[]
        for feat,bound in zip(row["oracle"]["features"],ref["clause_content_spans"],strict=True):
            a,b=bound
            kind=feat["complement"]
            complement=None
            if kind in {"OBJECT","PP"}:
                term=COMPLEMENTS[language][kind]
                after=feat["head_span"][1]
                start=text.index(term,after,b)
                assert text.find(term,start+1,b)<0
                complement=[start,start+len(term)]
            elif kind=="PREDICATIVE":
                start=text.rindex(" ",a,b)+1
                assert start>=feat["head_span"][1]
                complement=[start,b]
            requested_aspect=feat["aspect"]
            realized_aspect=requested_aspect
            if kind=="PREDICATIVE":
                # The independent realizer's predicative branch uses present
                # BE regardless of the sampled aspect in the child AST.
                start, stop=feat["head_span"]
                assert text[start:stop].casefold() in ({"est","sont"} if language=="fr" else {"is","are"})
                realized_aspect="SIMPLE"
            clauses.append({"domain":[a,b],"subject":feat["subject_span"],"head":feat["head_span"],
                            "complement_kind":kind,"complement":complement,"aspect":realized_aspect,
                            "requested_aspect":requested_aspect,"voice":feat["voice"]})
        out[row["id"]]={"clauses":clauses}
    return out


def local_checks(ref,a,scorer,lang):
    tokens={t["id"]:t for t in a.get("tokens",[])}
    groups={g["id"]:g for g in a.get("groups",[])}
    heads=defaultdict(list)
    for g in groups.values():
        if g.get("verbal_chain"):
            head=scorer._predicate_head(g,tokens)
            if head:
                heads[head].append(g)
    target=set()
    subject_matches=scorer._typed_subject_relations(a)
    ob_roles={
      "DIRECT_OBJECT":"OBJECT","OBLIQUE":"PP","OBLIQUE_COMPLEMENT":"PP",
      "PREDICATIVE_COMPLEMENT":"PREDICATIVE","SUBJECT_ATTRIBUTE":"PREDICATIVE",
      "ATTRIBUTE":"PREDICATIVE","SUBJECT_COMPLEMENT":"PREDICATIVE"}
    attachment_ok=True
    aspect_ok=True
    subject_ok=True
    for gold in ref["clauses"]:
        h=tuple(gold["head"])
        target.add((tuple(gold["subject"]),h))
        options=heads[h]
        if len(options)!=1:
            attachment_ok=aspect_ok=False
            continue
        node=options[0]
        chain=node["verbal_chain"]
        observed=set()
        for edge in a.get("dependencies",[]):
            if edge["head"]!=node["id"] or edge["relation"] not in ob_roles:
                continue
            dep=groups.get(edge["dependent"])
            if not dep:
                continue
            kind=ob_roles[edge["relation"]]
            # For a passive the overt agent/candidate is scored by its own
            # oracle. Other local obliques are not an asserted active PP.
            if gold["voice"]=="PASSIVE" and dep.get("head")=="par":
                continue
            span=dep["span"]
            if kind=="PREDICATIVE":
                span=tokens.get(dep.get("head_token_ref"),{}).get("span",span)
            observed.add((kind,tuple(span)))
        expected_complements=({(gold["complement_kind"],tuple(gold["complement"]))}
                              if gold["complement"] else set())
        attachment_ok=attachment_ok and observed==expected_complements
        actual=chain.get("aspect") or chain.get("tense_aspect")
        if lang=="en" and actual in {"SIMPLE","COPULAR","SIMPLE_PASSIVE"}:
            actual=chain.get("tense")
        allowed={
            "SIMPLE":{"PRESENT"},
            "PAST":{"COMPOUND_PAST","PAST"} if lang=="fr" else {"PAST"},
            "PERFECT":{"COMPOUND_PAST"} if lang=="fr" else {"PERFECT"},
            "PROGRESSIVE":{"PROGRESSIVE"},
        }
        aspect_ok=aspect_ok and actual in allowed.get(gold["aspect"],set())
    subject_ok=subject_matches==target
    return subject_ok,attachment_ok,aspect_ok


def score():
    import bootstrap,scorer
    from brody.linguistic.french_grammar import parse_utterance
    geometry=json.loads(GOLD.read_text(encoding="utf8"))
    roles=json.loads(FILE.read_text(encoding="utf8"))
    cells=defaultdict(Counter)
    with (HERE/"cross_roles_v2_cases.csv").open("w",encoding="utf8",newline="") as stream:
        w=csv.writer(stream);w.writerow(["id","subjects","complements","aspect","bounds","hierarchy","local_polarity","passive_spans","subtotal_exact"])
        for row in rows():
            a=parse_utterance(row["text"],language=row["language"]).structural_analysis
            ref=geometry[row["id"]]
            sentence=a or {}
            sub,comp,aspect=local_checks(roles[row["id"]],sentence,scorer,row["language"])
            bounds=check_boundaries(ref,row["text"],sentence)
            polarity,window,passive=scope_checks(ref,row["text"],sentence,scorer)
            hierarchy=window if window is not None else scorer._composition_check(row,sentence)
            metrics=dict(subject=int(sub),complement=int(comp),aspect=int(aspect),bounds=int(bounds),
                         hierarchy=int(hierarchy),polarity=int(polarity),passive_cases=int(passive is not None),
                         passive=int(passive is True),subtotal=int(all((sub,comp,aspect,bounds,hierarchy,polarity,passive is not False))))
            cells[row["family"],row["language"],row["series"]].update(n=1,**metrics)
            w.writerow([row["id"],sub,comp,aspect,bounds,hierarchy,polarity,passive,metrics["subtotal"]])
    columns=["n","subject","complement","aspect","bounds","hierarchy","polarity","passive_cases","passive","subtotal"]
    with (HERE/"cross_roles_v2_cells.csv").open("w",encoding="utf8",newline="") as f:
        w=csv.writer(f);w.writerow(["family","language","series",*columns,"full_certification"])
        for key,c in sorted(cells.items()):
            w.writerow([*key,*(c[col] for col in columns),"HOLD"])


if __name__=="__main__":
    if sys.argv[1]=="seal":
        with FILE.open("x",encoding="utf8") as f:json.dump(expected(),f,indent=2)
        print(hashlib.sha256(FILE.read_bytes()).hexdigest())
    else:
        score()
