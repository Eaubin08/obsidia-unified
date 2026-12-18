"""Conservative, provenance-aware comparison of source assertions."""
from __future__ import annotations

import json

from .contracts import RelationRecord, stable_identifier
from .semantic_alignment import align_assertions, assertion_identity
from .verification import compare_assertions


def assertion_source_ids(store, assertion):
    result=[]
    for source_id in assertion.get("provenance_ids",[]):
        if store.node_kind(source_id)=="source": result.append(source_id)
    for evidence_id in assertion.get("evidence_ids",[]):
        evidence=store.get_node(evidence_id)
        if evidence and store.node_kind(evidence_id)=="evidence" and evidence.get("source_id"):
            result.append(evidence["source_id"])
    return list(dict.fromkeys(source_id for source_id in result if store.node_kind(source_id)=="source"))


def _depends_on(store, source_id, target_id):
    if source_id==target_id: return True
    pending=[source_id]; seen=set()
    while pending and len(seen)<100:
        current=pending.pop()
        if current in seen: continue
        seen.add(current)
        source=store.get_node(current) or {}
        parents=list(source.get("parent_source_ids",[]))
        rows=store.db.execute("SELECT target FROM edges WHERE source=? AND predicate='DERIVED_FROM' LIMIT 100",(current,)).fetchall()
        parents.extend(row[0] for row in rows)
        if target_id in parents: return True
        pending.extend(parent for parent in parents if parent not in seen)
    return False


def _pair_independence(store, left_id, right_id):
    left=store.get_node(left_id) or {}; right=store.get_node(right_id) or {}
    if left_id==right_id or _depends_on(store,left_id,right_id) or _depends_on(store,right_id,left_id):
        return "dependent", "same source or declared upstream dependency"
    left_group=str(left.get("independence_group") or "").strip().casefold()
    right_group=str(right.get("independence_group") or "").strip().casefold()
    if left_group and right_group and left_group==right_group:
        return "dependent", "same declared independence group"
    left_provider=str(left.get("provider") or "").strip().casefold()
    right_provider=str(right.get("provider") or "").strip().casefold()
    if left_provider and right_provider and left_provider==right_provider:
        return "dependent_candidate", "same declared provider"
    if left_group and right_group and left_group!=right_group:
        return "independent_candidate", "distinct declared groups without a known dependency; independence is not proven"
    return "unassessed", "provider lineage or independence group is missing"


def source_independence(store, left, right):
    left_ids=assertion_source_ids(store,left); right_ids=assertion_source_ids(store,right)
    if not left_ids or not right_ids:
        return {"status":"unassessed","left_source_ids":left_ids,"right_source_ids":right_ids,"pairs":[],"independent_support_count":0}
    pairs=[]
    for left_id in left_ids:
        for right_id in right_ids:
            status,reason=_pair_independence(store,left_id,right_id)
            pairs.append({"left_source_id":left_id,"right_source_id":right_id,"status":status,"reason":reason})
    statuses={item["status"] for item in pairs}
    status="dependent" if statuses=={"dependent"} else "independent_candidate" if statuses=={"independent_candidate"} else "mixed" if len(statuses)>1 and statuses.issubset({"dependent","dependent_candidate","independent_candidate"}) else "unassessed"
    independent_groups={str((store.get_node(item["left_source_id"]) or {}).get("independence_group") or "") for item in pairs if item["status"]=="independent_candidate"}
    independent_groups|={str((store.get_node(item["right_source_id"]) or {}).get("independence_group") or "") for item in pairs if item["status"]=="independent_candidate"}
    return {"status":status,"left_source_ids":left_ids,"right_source_ids":right_ids,"pairs":pairs,
            "independent_support_count":len({value for value in independent_groups if value})}


def classify_comparison(comparison):
    status=comparison.get("status")
    if status=="not_comparable": return "NOT_COMPARABLE"
    mapping={"agreement_candidate":"AGREEMENT_CANDIDATE","contradiction_candidate":"CONTRADICTION_CANDIDATE",
             "context_difference":"CONTEXT_DIFFERENCE","conditions_difference":"CONTEXT_DIFFERENCE",
             "verification_method_difference":"CONTEXT_DIFFERENCE","reference_frame_difference":"CONTEXT_DIFFERENCE",
             "temporal_difference":"TEMPORAL_DIFFERENCE","unit_difference":"UNIT_DIFFERENCE",
             "insufficient_information":"INSUFFICIENT_EVIDENCE"}
    if status!="insufficient_information" and comparison.get("reason","").startswith("Assertions do not concern the same"):
        return "NOT_COMPARABLE"
    return mapping.get(status,"INSUFFICIENT_EVIDENCE")


def confront_pair(store, left, right, *, persist=True):
    alignment=align_assertions(left,right)
    if alignment["decision"] in {"EQUIVALENCE_CANDIDATE","PARTIAL_CORRESPONDENCE"}:
        left= {**left,"subject":alignment["left_identity_candidate"][0],"predicate":alignment["left_identity_candidate"][1]}
        right={**right,"subject":alignment["right_identity_candidate"][0],"predicate":alignment["right_identity_candidate"][1]}
        comparison=compare_assertions(left,right)
    else:
        comparison={"assertion_ids":[left.get("id"),right.get("id")],"automatic_resolution":False,"status":"insufficient_information" if alignment["decision"]=="INSUFFICIENT_EVIDENCE" else "not_comparable","reason":"Semantic identities do not align sufficiently for factual comparison."}
    classification=classify_comparison(comparison)
    independence=source_independence(store,left,right)
    source_ids=list(dict.fromkeys([*independence["left_source_ids"],*independence["right_source_ids"]]))
    evidence_ids=list(dict.fromkeys([*left.get("evidence_ids",[]),*right.get("evidence_ids",[])]))
    participants=list(dict.fromkeys([str(left.get("id","")),str(right.get("id","")),*source_ids]))
    relation_id=None
    if persist and len(participants)>=2:
        roles={str(left.get("id","")):"assertion_a",str(right.get("id","")):"assertion_b"}
        for index,source_id in enumerate(source_ids): roles[source_id]="evidence_source"
        epistemic="contradiction_candidate" if classification=="CONTRADICTION_CANDIDATE" else "candidate"
        relation=RelationRecord(id=stable_identifier("worldgraph.source_confrontation",left.get("id"),right.get("id")),
                                subject_id=str(left.get("id","")),object_id=str(right.get("id","")),participants=participants,participant_roles=roles,
                                predicate=classification,semantic={"alignment":alignment,"comparison":comparison,"source_independence":independence},
                                epistemic_status=epistemic,uncertainty=max(float(left.get("uncertainty",0.5)),float(right.get("uncertainty",0.5))),
                                provenance_ids=source_ids,evidence_ids=evidence_ids,
                                context={"automatic_resolution":False,"independent_truth_claimed":False,"conditions":comparison.get("differing_fields",[])})
        store.put_edge(relation); relation_id=relation.id
    result={"classification":classification,"alignment":alignment,"comparison":comparison,"source_independence":independence,
            "assertion_ids":[left.get("id"),right.get("id")],"source_ids":source_ids,"evidence_ids":evidence_ids,
            "relation_id":relation_id,"automatic_resolution":False}
    if persist: store.save_event("verification.source_confrontation",result)
    return result

