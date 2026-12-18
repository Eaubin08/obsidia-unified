"""Independent restrictive-relative oracle, with explicitly bounded certification."""
import csv
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REFERENCE = HERE / "extension_reference_v2.json"


def make_reference():
    # Surface realizations and their grammatical slots are authored together.
    # These templates use overt lexical finite active relatives and the
    # previously supported passive form; slots are never read from a parser.
    result = []
    for subj in ("The guard", "The child", "The boy"):
        for body, finite, comp in (("waited", "waited", None),
                                  ("opened the window", "opened", ("DIRECT_OBJECT","the window")),
                                  ("waited near the door", "waited", ("OBLIQUE","near the door"))):
            for final in ("fell", "stayed"):
                result.append((subj,body,finite,comp,final,"ACTIVE",None,None))
    result += [
        ("The letter", "was opened by the guards", "opened", None, "fell", "PASSIVE", "the guards", None),
        ("The doors", "were closed by the guards", "closed", None, "fell", "PASSIVE", "the guards", None),
        ("The letter", "was not opened by those guards", "opened", None, "stayed", "PASSIVE", "those guards", None),
        ("The guard of the house","opened the window","opened",("DIRECT_OBJECT","the window"),"waited","ACTIVE",None,"the house"),
        ("The guards of the house","opened the window","opened",("DIRECT_OBJECT","the window"),"waited","ACTIVE",None,"the house"),
    ]
    cases = []
    for i, (noun,body,head,comp,main,voice,agent,rival) in enumerate(result,1):
        connective = "that" if voice=="PASSIVE" or rival else "who"
        text = f"{noun} {connective} {body} {main}."
        left = len(noun)+1
        end = left+len(connective)+1+len(body)
        def relative_span(term):
            at = text.index(term,left+len(connective)+1,end)
            return [at,at+len(term)]
        antecedent = [0,len(noun)]
        relative_head = relative_span(head)
        matrix = [end+1,end+1+len(main)]
        marker = [left,left+len(connective)]
        subject = marker if rival else antecedent
        dependencies = [["SUBJECT",relative_head,subject],["SUBJECT",matrix,antecedent]]
        if comp:
            relation,surface=comp
            dependencies.append([relation,relative_head,relative_span(surface)])
        if voice=="PASSIVE":
            dependencies.extend([["PATIENT",relative_head,subject],["AGENT",relative_head,relative_span(agent)]])
        rivals = [antecedent,[noun.index(rival),len(noun)]] if rival else []
        cases.append({
            "id":f"X36-REL-{i:03}", "language":"en","text":text,
            "ast":{"kind":"RESTRICTIVE_SUBJECT_RELATIVE","voice":voice,
                   "matrix_tense":"PAST","relative_tense":"PAST","relative_negative": " not " in f" {body} ",
                   "object_or_pp":comp[0] if comp else None},
            "dependencies":dependencies, "antecedent":None if rivals else antecedent,
            "nominal_tail":rivals[1] if rivals else None,
            "antecedent_candidates":rivals, "marker":marker,
            "relative_head":relative_head,"matrix_head":matrix,
            "relative_clause":[left,end],"matrix_content":[antecedent,matrix],
        })
    return cases


def evaluate(row, a, scorer):
    nodes={g["id"]:g for g in a.get("groups",[])}
    tokens={t["id"]:t for t in a.get("tokens",[])}
    all_nodes=nodes|tokens
    heads={scorer._predicate_head(g,tokens):g for g in nodes.values() if g.get("verbal_chain")}
    rel=tuple(row["relative_head"]); main=tuple(row["matrix_head"])
    wanted={(role,tuple(h),tuple(d)) for role,h,d in row["dependencies"]}
    domain={"SUBJECT","DIRECT_OBJECT","OBLIQUE"}
    if row["ast"]["voice"]=="PASSIVE":
        domain|={"PATIENT","AGENT"}
    got=set()
    for e in a.get("dependencies",[]):
        if e["relation"] not in domain or e["head"] not in nodes or e["dependent"] not in all_nodes:
            continue
        head=scorer._predicate_head(nodes[e["head"]],tokens)
        tail=tuple(all_nodes[e["dependent"]]["span"])
        if head:
            got.add((e["relation"],head,tail))
    checks={"edges_exact":got==wanted}
    r,m=heads.get(rel,{}),heads.get(main,{})
    rc,mc=nodes.get(r.get("parent"),{}),nodes.get(m.get("parent"),{})
    checks["clauses_exact"]=(len(heads)==2 and rc.get("span")==row["relative_clause"]
                              and mc.get("local_spans")==row["matrix_content"]
                              and rc.get("parent")==mc.get("id") and "parent" in rc)
    rv,mv=r.get("verbal_chain",{}),m.get("verbal_chain",{})
    checks["finite_features"]=(rv.get("voice")==row["ast"]["voice"]
                                and rv.get("tense")==row["ast"]["relative_tense"]
                                and rv.get("negative") is row["ast"]["relative_negative"]
                                and mv.get("tense")==row["ast"]["matrix_tense"]
                                and mv.get("negative") is False)
    marker_refs={t["id"] for t in tokens.values() if t["span"]==row["marker"]}
    links=[x for x in a.get("structural_clause_relations",[]) if x.get("kind")=="RELATIVE_MODIFIES_NOMINAL"]
    alternatives=[x for x in a.get("alternatives",[]) if x.get("kind")=="RELATIVE_ANTECEDENT_AMBIGUITY"]
    if row["antecedent_candidates"]:
        checks["antecedent"]=not links and len(alternatives)==1 and any(
            x.get("selected") is None and x.get("relative_marker_ref") in marker_refs
            and sorted(x["candidate_spans"])==sorted(row["antecedent_candidates"]) for x in alternatives)
        checks["no_agent_selection"]=not any(e["relation"]=="AGENT" and e["head"]==r.get("id")
                                               for e in a.get("dependencies",[]))
        checks["nominal_tail"]=any(e["relation"]=="NOMINAL_COMPLEMENT"
                                    and nodes.get(e["dependent"],{}).get("span")==row["nominal_tail"]
                                    and nodes.get(e["head"],{}).get("span")==row["matrix_content"][0]
                                    for e in a.get("dependencies",[]))
    else:
        checks["antecedent"]=len(links)==1 and not alternatives and any(
            x.get("source")==rc.get("id") and x.get("antecedent_span")==row["antecedent"]
            and x.get("relative_marker_ref") in marker_refs for x in links)
    return checks,(len(got&wanted),len(got-wanted),len(wanted-got))


def score(mode):
    if mode=="baseline":
        sys.path.insert(0,str(HERE.parent/"x35-isolated"))
    import bootstrap
    import scorer
    from brody.linguistic.french_grammar import parse_utterance
    rows=json.loads(REFERENCE.read_text(encoding="utf8"))
    with (HERE/f"extension_{mode}.csv").open("w",encoding="utf8",newline="") as stream:
        w=csv.writer(stream)
        w.writerow(["id","voice","ambiguous_antecedent","status","tp","fp","fn","remaining"])
        for row in rows:
            a=parse_utterance(row["text"],language="en").structural_analysis
            checks,edges=evaluate(row,a,scorer)
            status="PASS" if all(checks.values()) else "PARTIAL" if any(checks.values()) else "FAIL"
            w.writerow([row["id"],row["ast"]["voice"],bool(row["antecedent_candidates"]),status,
                        *edges,"+".join(c for c,ok in checks.items() if not ok)])


if __name__=="__main__":
    if sys.argv[1]=="seal":
        with REFERENCE.open("x",encoding="utf8") as stream:
            json.dump(make_reference(),stream,indent=2)
        print(hashlib.sha256(REFERENCE.read_bytes()).hexdigest())
    else:
        score(sys.argv[1])
