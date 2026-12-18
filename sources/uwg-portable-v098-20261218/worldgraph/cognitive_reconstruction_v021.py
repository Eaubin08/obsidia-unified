"""Persistent cognitive issue queue and evidence-aware reconstruction (V0.21).

This module extends the canonical graph runtime. Candidate reconstruction never
overwrites the source proposition and is promoted only within its stated scope.
"""
from __future__ import annotations

import re
from collections import Counter
from typing import Any

from .contracts import CapabilityDescriptor, KnowledgeGap, RelationRecord, stable_identifier, utc_now

_REFS = {
    "en": {"it": "pronoun", "they": "pronoun", "them": "pronoun", "which": "relative", "who": "relative", "that": "demonstrative_or_complementizer", "these": "demonstrative", "those": "demonstrative", "the rest": "quantitative", "this amount": "quantitative", "that amount": "quantitative", "the amount": "quantitative", "the quantity": "quantitative", "this quantity": "quantitative", "the former": "anaphoric_nominal", "the latter": "anaphoric_nominal"},
    "fr": {"il": "pronoun", "elle": "pronoun", "ils": "pronoun", "elles": "pronoun", "qui": "relative", "dont": "relative", "celui-ci": "demonstrative", "celle-ci": "demonstrative", "ce dernier": "anaphoric_nominal", "cette dernière": "anaphoric_nominal", "le reste": "quantitative", "cette quantité": "quantitative", "cette valeur": "quantitative"},
}
_NONREFERENTIAL = {"en": {"it is", "it was", "it seems", "it appears", "it remains"}, "fr": {"il y a", "il faut", "il semble", "il s'agit"}}
_ENTITY_TYPES = {"water": {"substance", "material", "fluid", "water"}, "amount": {"quantity", "amount", "proportion", "percentage"}, "it": set(), "which": set(), "that": set()}
_STOP = {"the", "a", "an", "of", "to", "and", "or", "is", "are", "was", "were", "be", "in", "on", "for", "with", "it", "this", "that", "they", "them", "which", "who", "we", "you", "il", "elle", "qui", "dont", "de", "des", "les", "la", "le", "un", "une", "et", "ou", "dans", "sur", "par", "pour"}

def _tokens(text: Any) -> set[str]:
    return {t.casefold() for t in re.findall(r"[\w\u00c0-\u024f]+", str(text)) if len(t) > 2 and t.casefold() not in _STOP}

def _lang(item: dict) -> str:
    return "fr" if str(item.get("language", "")).casefold().startswith("fr") else "en"

def _mention_type(item: dict) -> tuple[str, str, str] | None:
    lang = _lang(item)
    for field in ("subject", "object_value"):
        norm = " ".join(str(item.get(field, "")).strip().casefold().split())
        if not norm:
            continue
        for form, kind in sorted(_REFS[lang].items(), key=lambda pair: -len(pair[0])):
            if norm == form or norm.startswith(form + " "):
                cue = form
                if any(norm.startswith(x) for x in _NONREFERENTIAL[lang]):
                    return None
                if cue in {"that", "which", "qui", "dont"} and item.get("context", {}).get("reference_status") not in {"unresolved_pronoun", "unresolved_discourse_reference"}:
                    # These forms also introduce complements; require a reference cue.
                    if not re.search(r"\b(that|which|qui|dont)\b", str(item.get("context", {}).get("linguistic_role", "")), re.I):
                        return None
                return cue, kind, field
    return None

def _candidate_score(target: dict, antecedent: dict, role: str, position_delta: int, kind: str, mention_field: str, active_concept_ids: set[str], active_memory_records: list[dict] | None = None, active_identity_groups: list[dict] | None = None) -> dict:
    label = str(antecedent.get(role, "")).strip()
    score = 0.0
    reasons, hard = [], []
    # A true grammatical incompatibility is a hard rejection, not a score penalty.
    mention = str(target.get(mention_field, "")).casefold()
    if mention in {"they", "them", "these", "those", "ils", "elles"} and antecedent.get("context", {}).get("number") == "singular":
        hard.append("number_mismatch")
    if mention in {"they", "them", "these", "those", "ils", "elles"} and antecedent.get("context", {}).get("number") is None:
        head = re.findall(r"[A-Za-zÀ-ÿ]+", label)
        if head and head[-1].casefold() not in {"people", "children", "data", "media", "species", "fish", "personnel"} and not head[-1].casefold().endswith("s"):
            hard.append("probable_singular_antecedent")
    if mention in {"it", "il", "elle"} and antecedent.get("context", {}).get("number") == "plural":
        hard.append("number_mismatch")
    if not label or label.casefold() in {"we", "you", "i", "us", "je", "nous", "on"}:
        hard.append("non_entity_or_deictic_candidate")
    concept_id = antecedent.get("subject_concept_id" if role == "subject" else "object_concept_id")
    # Prefer nominal arguments with stable identities; avoid assigning an implicit
    # human pronoun or a proposition fragment to an entity.
    if concept_id:
        score += 1.0; reasons.append("linked_concept_identity")
        if concept_id in active_concept_ids and _tokens(label) == _tokens(str(antecedent.get("context", {}).get("canonical_label", label))):
            score += .5; reasons.append("concept_reactivated_from_shared_graph_memory")
        repeated_group=next((group for group in (active_identity_groups or []) if str(group.get("identity_id"))==str(concept_id) and len(group.get("occurrences",[]))>1),None)
        if repeated_group:
            # Multiple representations of one explicit identity aid contextual
            # lookup but are dependent views, never corroborating evidence.
            score += .2; reasons.append("stable_identity_reactivated_across_representations_not_independent_evidence")
    memory_links=[]
    for row in active_memory_records or []:
        record=row.get("record",row) if isinstance(row,dict) else {}
        rid=str(record.get("id",row.get("id", ""))) if isinstance(record,dict) else ""
        anchors=set()
        if rid: anchors.add(rid)
        for key in ("referenced_ids","provenance_ids","evidence_ids","source_ids"):
            value=record.get(key,[]) if isinstance(record,dict) else []
            if isinstance(value,list): anchors.update(str(x) for x in value if x)
        for key in ("proposition_id","source_proposition_id","concept_id","entity_id","canonical_id"):
            value=record.get(key) if isinstance(record,dict) else None
            if value: anchors.add(str(value))
        if isinstance(row,dict):
            anchors.update(str(x) for x in row.get("related_ids",[]) if x)
            for relation in row.get("relations",[]):
                if isinstance(relation,dict): anchors.update(str(relation.get(k)) for k in ("subject_id","object_id") if relation.get(k))
        if antecedent.get("id") in anchors or concept_id and concept_id in anchors:
            memory_links.append(rid or str(record.get("label","memory-record")))
    if memory_links:
        score += 1.0
        reasons.append("active_memory_explicitly_anchors_candidate")
    pred = str(target.get("predicate", "")).casefold()
    arg_role = "subject" if target.get("subject_concept_id") else "object"
    if role == "subject" and arg_role == "subject":
        score += .35; reasons.append("same_discourse_role")
    if role == "object" and any(x in pred for x in ("affect", "depend", "cause", "impact", "contain", "use", "measure")):
        score += .25; reasons.append("predicate_argument_compatibility_candidate")
    target_terms = _tokens(" ".join(str(target.get(k, "")) for k in ("predicate", "object_value", "conditions")))
    ant_terms = _tokens(" ".join(str(antecedent.get(k, "")) for k in ("subject", "predicate", "object_value", "domain")))
    overlap = target_terms & ant_terms
    if overlap:
        score += min(.6, .2 * len(overlap)); reasons.append("semantic_context_overlap:" + ",".join(sorted(overlap)[:5]))
    score += max(0.0, .35 * (1.0 - min(position_delta, 20) / 20)); reasons.append("discourse_distance")
    if kind == "quantitative":
        quantity = re.compile(r"\b(amount|quantity|proportion|fraction|percent|percentage|remainder|rest|quantit|proportion|reste|valeur)\b", re.I)
        if not quantity.search(label + " " + str(antecedent.get("object_value", ""))):
            hard.append("not_quantitative_antecedent")
        else:
            score += .8; reasons.append("quantitative_head_match")
    return {"entity_id": concept_id, "label": label, "source_proposition_id": antecedent["id"], "role": role,
            "score": round(score, 4), "reasons": reasons, "hard_incompatibilities": hard,
            "accepted_candidate": not hard, "position_delta": position_delta}

def install_cognitive_reconstruction(engine, registry) -> None:
    def detect(ctx, payload):
        ids = payload.get("proposition_ids") or [x["id"] for x in ctx.store.list_nodes("semantic_proposition", int(payload.get("limit", 5000)))]
        results, counts = [], Counter()
        for pid in ids:
            item = ctx.store.get_node(str(pid))
            if not item or ctx.store.node_kind(str(pid)) != "semantic_proposition":
                continue
            hit = _mention_type(item)
            if not hit:
                counts["not_reference_or_ordinary_entity"] += 1
                continue
            form, kind, field = hit
            result = {"proposition_id": item["id"], "mention": form, "reference_type": kind,
                      "language": _lang(item), "source_locator": item.get("source_locator"),
                      "detection_basis": "lexical_grammar_plus_existing_context_markers",
                      "status": "detected_candidate", "original_preserved": True}
            results.append(result); counts[kind] += 1
        return {"status": "reference_detection_complete", "counts": dict(counts), "results": results,
                "limitations": ["Detection is candidate generation; discourse and domain evidence are required for identity resolution."]}

    def ingest(ctx, payload):
        loss = payload.get("loss_register") or {}
        if payload.get("summary_id"):
            summary = ctx.store.get_node(str(payload["summary_id"]))
            if not summary or ctx.store.node_kind(str(payload["summary_id"])) != "knowledge_summary":
                raise ValueError("summary_id must refer to a stored knowledge_summary")
            loss = summary.get("context", {}).get("loss_register", {})
        entries = list(loss.get("excluded_or_unresolved", []))
        created, existing = [], []
        for entry in entries:
            pid = str(entry.get("proposition_id", ""))
            prop = ctx.store.get_node(pid) if pid else None
            if not prop:
                continue
            iid = stable_identifier("worldgraph.v021.cognitive_problem", pid, entry.get("reason", "unknown"))
            prior = ctx.store.get_node(iid)
            if prior:
                existing.append(iid); continue
            reason = str(entry.get("reason", "unknown"))
            problem_type = "reference" if "reference" in reason or _mention_type(prop) else "grammatical" if any(x in reason for x in ("clause", "argument", "passive", "subject", "truncat")) else "reformulation" if "reformulation" in reason else "semantic_composition"
            record = {"id": iid, "label": f"Cognitive reconstruction: {reason[:100]}", "record_type": "cognitive_reconstruction_problem",
                      "problem_type": problem_type, "state": "DETECTED", "original_proposition_id": pid,
                      "original_proposition": prop, "defect": reason, "available_information": {"source_id": prop.get("source_id"), "source_locator": prop.get("source_locator"), "conditions": prop.get("conditions", [])},
                      "missing_dependencies": [], "attempts": [], "created_at": utc_now(),
                      "epistemic_status": "problem_candidate", "provenance_ids": [prop.get("source_id")] if prop.get("source_id") else [],
                      "context": {"source_summary_id": payload.get("summary_id"), "source_loss_status": entry.get("reference_status", "unknown"), "reconstruction_only": True}}
            ctx.store.put_node(record, "cognitive_reconstruction_problem"); created.append(iid)
        ctx.store.save_event("cognitive.v021.problems_ingested", {"created": len(created), "existing": len(existing)})
        return {"status": "problems_ingested", "created_ids": created, "created_count": len(created), "existing_count": len(existing)}

    def list_problems(ctx, payload):
        items = ctx.store.list_nodes("cognitive_reconstruction_problem", int(payload.get("limit", 500)))
        state = payload.get("state")
        if state: items = [x for x in items if x.get("state") == state]
        return {"status": "ok", "count": len(items), "problems": items}

    def reconstruct(ctx, payload):
        issue_id = str(payload.get("problem_id", ""))
        problem = ctx.store.get_node(issue_id)
        if not problem or ctx.store.node_kind(issue_id) != "cognitive_reconstruction_problem":
            raise ValueError("problem_id must identify a persisted cognitive reconstruction problem")
        original = problem.get("original_proposition", {})
        source_id = original.get("source_id")
        all_props = ctx.store.list_nodes("semantic_proposition", 1000)
        props = [p for p in all_props if p.get("source_id") == source_id]
        props.sort(key=lambda p: (int(re.search(r"sentence:(\d+)", str(p.get("source_locator", ""))).group(1)) if re.search(r"sentence:(\d+)", str(p.get("source_locator", ""))) else 10**8))
        target_index = next((i for i,p in enumerate(props) if p["id"] == original.get("id")), -1)
        hit = _mention_type(original)
        candidates, activated = [], []
        if hit and target_index >= 0:
            mention, ref_type, field = hit
            query_terms = _tokens(" ".join(str(original.get(k,"")) for k in ("predicate","object_value","conditions","domain")))
            query = " ".join(sorted(query_terms)[:7]) or mention
            recalled = ctx.store.search(query, limit=30, kinds=["concept", "entity", "definition", "method", "explanatory_model"])
            supplied = [ctx.store.get_node(str(rid)) for rid in payload.get("active_memory_ids", []) if ctx.store.get_node(str(rid))]
            structured_supplied=[]
            for candidate in payload.get("active_memory_records", []):
                if not isinstance(candidate,dict): continue
                rid=str(candidate.get("id") or candidate.get("record",{}).get("id", ""))
                stored=ctx.store.get_node(rid) if rid else None
                if stored:
                    structured_supplied.append({**candidate,"record":stored})
            identity_groups=[x for x in payload.get("active_identity_groups",[]) if isinstance(x,dict)]
            active_ids = {str(rec.get("id")) for rec in [*recalled, *supplied, *[x["record"] for x in structured_supplied]]}
            for rec in recalled:
                activated.append({"id": rec.get("id"), "kind": ctx.store.node_kind(rec.get("id", "")), "label": rec.get("label"), "epistemic_status": rec.get("epistemic_status")})
            for rec in supplied:
                if rec.get("id") not in {x.get("id") for x in activated}:
                    activated.append({"id": rec.get("id"), "kind": ctx.store.node_kind(rec.get("id", "")), "label": rec.get("label"), "epistemic_status": rec.get("epistemic_status"), "activation_source": "method_composition"})
            for idx, antecedent in enumerate(props[:target_index]):
                for role in ("subject", "object_value"):
                    cand = _candidate_score(original, antecedent, role, target_index-idx, ref_type, field, active_ids, structured_supplied, identity_groups)
                    if cand["entity_id"] or cand["hard_incompatibilities"]:
                        candidates.append(cand)
            candidates.sort(key=lambda c: (bool(c["hard_incompatibilities"]), -c["score"]))
        valid = [c for c in candidates if c["accepted_candidate"]]
        winner = valid[0] if valid else None
        runner = valid[1] if len(valid) > 1 else None
        margin = winner["score"] - runner["score"] if winner and runner else (winner["score"] if winner else 0)
        # A quantitative anaphor needs a denominator/operation model that this
        # resolver does not yet have; keep it candidate-only. Also require a
        # decisive candidate margin and prevent arbitrary nearest-entity fill.
        resolved = bool(winner and hit and hit[1] != "quantitative" and winner.get("entity_id") and winner["score"] >= 1.65 and margin >= .5 and (len(valid) == 1 or winner["score"] - runner["score"] >= .75))
        reconstructed = None
        if resolved:
            reconstructed = dict(original)
            id_field = "subject_concept_id" if field == "subject" else "object_concept_id"
            reconstructed[field] = winner["label"]; reconstructed[id_field] = winner["entity_id"]
            reconstructed["id"] = stable_identifier("worldgraph.v021.reconstructed_proposition", original["id"], winner["source_proposition_id"], field)
            reconstructed["epistemic_status"] = "reconstructed_candidate"
            reconstructed["context"] = dict(original.get("context", {})) | {"reconstructed_from": original["id"], "antecedent_proposition_id": winner["source_proposition_id"], "resolution_status": "candidate_resolved_in_scope", "original_text_preserved": True}
            reconstructed["uncertainty"] = max(.2, float(original.get("uncertainty", .45)) * .7)
            ctx.store.put_node(reconstructed, "semantic_proposition")
            ctx.store.put_edge(RelationRecord(id=stable_identifier("worldgraph.v021.reconstruction_edge", reconstructed["id"], original["id"]), subject_id=reconstructed["id"], object_id=original["id"], participants=[reconstructed["id"], original["id"]], predicate="CANDIDATE_RECONSTRUCTION_OF", semantic={"antecedent_proposition_id": winner["source_proposition_id"], "field": field}, epistemic_status="candidate", uncertainty=reconstructed["uncertainty"], provenance_ids=[source_id] if source_id else [], context={"verified": False, "source_original_preserved": True}))
        rejected_prior = []
        if not resolved:
            for old_attempt in problem.get("attempts", []):
                old_id = old_attempt.get("reconstructed_proposition_id")
                old = ctx.store.get_node(old_id) if old_id else None
                if old and ctx.store.node_kind(old_id) == "semantic_proposition":
                    old["epistemic_status"] = "rejected_candidate"
                    old["context"] = dict(old.get("context", {})) | {"rejected_by_v021_revision": True, "rejection_reason": "later constraint review did not support reconstruction"}
                    ctx.store.put_node(old, "semantic_proposition")
                    rejected_prior.append(old_id)
        state = "CANDIDATE_RECONSTRUCTION" if reconstructed else "AMBIGUOUS" if len(valid) > 1 else "UNRESOLVED"
        attempt = {"at": utc_now(), "state": state, "reference_type": hit[1] if hit else "not_detected", "candidates": candidates[:30], "activated_memory": activated,
                   "selected_candidate": winner if resolved else None, "reconstructed_proposition_id": reconstructed.get("id") if reconstructed else None,
                   "rejected_prior_reconstruction_ids": rejected_prior,
                   "verification": "not_independently_verified", "methods": ["reference_type_detection", "grammatical_and_semantic_candidate_filtering", "source_local_memory_search"]}
        problem["attempts"] = problem.get("attempts", []) + [attempt]; problem["state"] = state
        problem["last_attempt_at"] = attempt["at"]; problem["activated_memory_ids"] = list(dict.fromkeys([*(problem.get("activated_memory_ids") or []), *[x["id"] for x in activated if x.get("id")]]))
        ctx.store.put_node(problem, "cognitive_reconstruction_problem")
        ctx.store.save_event("cognitive.v021.reconstruction", {"problem_id": issue_id, "state": state, "candidate_count": len(candidates), "memory_count": len(activated), "reconstructed_id": attempt["reconstructed_proposition_id"]})
        memory_effects={"structured_records_consumed":len(structured_supplied) if hit and target_index>=0 else 0,
                        "candidate_scores_with_memory_anchor":sum("active_memory_explicitly_anchors_candidate" in c.get("reasons",[]) for c in candidates),
                        "candidate_scores_with_reactivated_identity_group":sum("stable_identity_reactivated_across_representations_not_independent_evidence" in c.get("reasons",[]) for c in candidates),
                        "source_records_remain_unmodified":True}
        return {"status": state, "problem_id": issue_id, "reference": hit, "candidates": candidates, "selected_candidate": winner if resolved else None,
                "activated_memory": activated, "memory_effects":memory_effects,"reconstructed_proposition": reconstructed, "attempt": attempt,
                "limitations": ["A high-ranked antecedent is a candidate, not scientific verification.", "Current reconstruction handles source-local nominal/pronominal references; acquisition and independent truth evaluation remain separate steps."]}

    def resume(ctx, payload):
        eligible = {"DETECTED", "CLASSIFIED", "UNRESOLVED", "AMBIGUOUS"}
        if payload.get("retry_candidates"):
            eligible.add("CANDIDATE_RECONSTRUCTION")
        unresolved = [p for p in ctx.store.list_nodes("cognitive_reconstruction_problem", int(payload.get("limit", 500))) if p.get("state") in eligible]
        results = [reconstruct(ctx, {"problem_id": p["id"]}) for p in unresolved[:int(payload.get("budget", 25))]]
        return {"status": "reconstruction_queue_processed", "attempted": len(results), "results": results}

    def resolve_references(ctx, payload):
        detection = detect(ctx, payload)
        current = ctx.store.list_nodes("cognitive_reconstruction_problem", 1000)
        known = {p.get("original_proposition_id") for p in current}
        new_entries = [{"proposition_id": r["proposition_id"], "reason": "reference:" + r["reference_type"], "reference_status": "detected_candidate"}
                       for r in detection["results"] if r["proposition_id"] not in known]
        if new_entries:
            ingest(ctx, {"loss_register": {"excluded_or_unresolved": new_entries}})
        current = ctx.store.list_nodes("cognitive_reconstruction_problem", 1000)
        problem_by_prop = {p.get("original_proposition_id"): p["id"] for p in current}
        attached = []
        for ref in detection["results"]:
            pid = ref["proposition_id"]
            problem_id = problem_by_prop.get(pid)
            result = reconstruct(ctx, {"problem_id": problem_id}) if problem_id and payload.get("reconstruct", False) else None
            resolution_status = result.get("status") if result else "queued_for_reconstruction"
            gap = KnowledgeGap(id=stable_identifier("worldgraph.v021.reference_gap", pid, ref["mention"]),
                objective=f"Resolve contextual reference in proposition {pid}", gap_type="unresolved_contextual_reference",
                description=f"A {ref['reference_type']} reference candidate '{ref['mention']}' needs contextual verification.",
                required_for=pid, available_record_ids=[pid], resolution_conditions=["Check grammatical agreement", "Check semantic and domain compatibility", "Preserve ambiguity when evidence is insufficient"],
                epistemic_status="candidate")
            ctx.store.put_node(gap, "knowledge_gap")
            attached.append({**ref, "problem_id": problem_id, "knowledge_gap_id": gap.id, "reconstruction": result,
                             "resolution_status": resolution_status})
        return {"status": "reference_resolution_candidates_recorded", "count": len(attached), "results": attached,
                "automatically_resolved": 0, "automatic_fact_promotion": False, "source_propositions_preserved": True}

    for name, handler, desc in [
        ("semantics.detect_references_v021", detect, "Distinguish candidate discourse references from ordinary named entities and noun phrases"),
        ("semantics.resolve_references", resolve_references, "Use V0.21 reference typing and persistent reconstruction problems; preserve abstention and source propositions"),
        ("cognitive.problems.ingest_losses", ingest, "Convert persisted summary exclusions into a resumable cognitive problem queue"),
        ("cognitive.problems.list", list_problems, "Retrieve persisted cognitive reconstruction problems by state"),
        ("cognitive.reconstruct", reconstruct, "Activate relevant graph memory, discriminate source-local antecedents, and persist candidate reconstruction without overwriting source"),
        ("cognitive.reconstruct_resume", resume, "Resume unresolved cognitive reconstruction problems through the canonical runtime graph"),
    ]:
        registry.register(CapabilityDescriptor(name=name, version="0.21", description=desc), handler,
                          replace=(name == "semantics.resolve_references"))
