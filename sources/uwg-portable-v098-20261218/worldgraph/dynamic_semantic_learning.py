"""Dynamic semantic reuse over UWG's canonical graph.

Learning here means persisting evidence-backed candidate structures and reusing
them under their observed conditions. It does not mutate parser code or claim
general language understanding.
"""
from __future__ import annotations

import hashlib
import re
from typing import Any

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now
from .semantic_composition import _parse_equation, _realize, analyze_text


def _tokens(text: str) -> set[str]:
    return {x.casefold() for x in re.findall(r"[\w\u00c0-\u024f]+", text) if len(x) > 2}


def _resolve_document_references(ctx, text: str, deep: dict[str, Any], native: dict[str, Any], scope: str) -> list[dict[str, Any]]:
    """Use the recovered scoped resolver with UWG-owned, exact-label anchors."""
    from ._donor_grammar.discourse_references import resolve_contextual_antecedents
    rows = deep.get("sentences", [])
    frames = native.get("frames", [])
    frames_by_hash = {str(frame.get("sentence_sha256", "")): frame for frame in frames}
    language = deep.get("language", "fr")
    scope_id = scope or ctx.request_id
    prior = []
    results = []
    resolver_cache = {}
    for index, row in enumerate(rows):
        start, end = int(row.get("start", 0)), int(row.get("end", 0))
        current = text[start:end]
        if not current:
            continue
        if prior:
            try:
                # The donor resolver re-evaluates antecedent candidates. Keep
                # the search bounded to recent discourse context instead of
                # reparsing the entire document at every sentence (quadratic
                # work on long books). Scope and unresolved status are kept.
                active_prior = prior[-8:]
                cache_key = (language, current.casefold(), tuple(str(x.get("text", "")).casefold() for x in active_prior))
                result = resolver_cache.get(cache_key)
                if result is None:
                    result = resolve_contextual_antecedents(active_prior, current_text=current,
                        language=language, scope_id=scope_id, inventory_complete=False)
                    resolver_cache[cache_key] = result
                if result.get("bindings"):
                    results.append({"sentence_ordinal": row.get("ordinal", index + 1),
                        "bindings": result["bindings"], "rejected": result.get("rejected", []),
                        "context_window_sentences": len(active_prior),
                        "status": "candidate_only", "historical_boundary": {
                            "authority": result.get("authority"), "memory_write": result.get("memory_write"),
                            "verified_fact": result.get("verified_fact")}})
            except (ValueError, KeyError, TypeError):
                pass
        frame = frames_by_hash.get(str(row.get("sha256", "")), {})
        structure = frame.get("structural_analysis", {})
        groups = {g.get("id"): g for g in structure.get("groups", [])
                  if g.get("id") and g.get("kind") == "NP"}
        argument_ids = {d.get("dependent") for d in structure.get("dependencies", [])
                        if d.get("relation") in {"SUBJECT", "DIRECT_OBJECT"} and d.get("source_rule")}
        mentions = []
        for group_id in argument_ids:
            group = groups.get(group_id, {})
            label, span = str(group.get("text", "")).strip(), group.get("span")
            if not label or not span:
                continue
            for concept in ctx.store.search(label, limit=4, kinds=["concept"], domain=None):
                if str(concept.get("label", "")).casefold() == label.casefold():
                    mentions.append({"span": span, "entity_ref": concept["id"],
                        "provenance": {"source_id": scope, "frame_id": frame.get("frame_id"),
                                       "source_locator": frame.get("source_locator")},
                        "features": {}, "pronoun_forms": None})
                    break
        prior.append({"id": frame.get("frame_id", f"turn:{index}"), "scope_id": scope_id,
                      "text": current, "mentions": mentions})
        if len(prior) > 8:
            prior = prior[-8:]
    return results


def install_dynamic_semantic_learning(engine, registry):
    def interpret(ctx, data):
        text = str(data.get("text", ""))
        domain = str(data.get("domain", "unknown"))
        source_id = str(data.get("source_id", ""))
        analysis = analyze_text(text, domain, source_id)
        activated: list[dict[str, Any]] = []
        query_terms = _tokens(text)
        # Retrieve concepts from the shared graph; lexical overlap only proposes
        # candidates. Domain agreement and exact label/alias checks are recorded.
        for item in ctx.store.search(text, limit=80, kinds=["concept"], domain=None):
            label = str(item.get("label", ""))
            aliases = item.get("context", {}).get("aliases", [])
            exact = label.casefold() in text.casefold() or any(str(a).casefold() in text.casefold() for a in aliases)
            overlap = len(query_terms & _tokens(label))
            if not exact and overlap == 0:
                continue
            same_domain = domain.casefold() == str(item.get("domain", "unknown")).casefold()
            activated.append({"record_id": item["id"], "label": label, "domain": item.get("domain", "unknown"), "definition": item.get("definition", ""), "match_basis": "exact_label_or_alias" if exact else "token_candidate", "domain_match": same_domain, "interpretation_effect": "candidate_context_only"})
            if len(activated) >= 20:
                break
        context_packet = []
        for kind in ("semantic_proposition", "knowledge_summary", "procedural_knowledge",
                     "mathematical_expression", "etymological_knowledge", "linguistic_frame", "memory"):
            for item in ctx.store.search(text, limit=8, kinds=[kind], domain=None):
                context_packet.append({"record_id": item.get("id", ""), "kind": kind,
                    "label": item.get("label", item.get("subject", item.get("expression", ""))),
                    "domain": item.get("domain", "unknown"),
                    "epistemic_status": item.get("epistemic_status", item.get("context", {}).get("epistemic_status", "unknown")),
                    "source_ids": item.get("provenance_ids", [item.get("source_id")] if item.get("source_id") else []),
                    "conditions": item.get("conditions", []),
                    "definition": str(item.get("definition", ""))[:600],
                    "content": str(item.get("content", ""))[:800],
                    "context": item.get("context", {})})
        context_packet = list({x["record_id"]: x for x in context_packet if x.get("record_id")}.values())[:40]
        from .linguistic_engine import parse_document
        deep = parse_document(text, domain, source_id, str(data.get("language", "")))
        from .donor_linguistic_adapter import analyze_with_donor
        native = analyze_with_donor(text, deep, source_id=source_id, domain=domain,
                                    language=deep.get("language", analysis.get("language", "und")))
        deep["donor_analysis"] = native
        from .donor_linguistic_adapter import merge_proposition_candidates
        candidate_rows = merge_proposition_candidates(list(analysis.get("proposition_candidates", [])),
                                                       native.get("proposition_candidates", []))
        analysis["proposition_candidates"] = candidate_rows
        analysis["status"] = "partial" if native.get("limitations") else "complete_for_supported_patterns" if candidate_rows else "unresolved"
        analysis["limitations"] = list(dict.fromkeys([*analysis.get("limitations", []), *native.get("limitations", [])]))
        analysis["parser_comparison"] = {"spacy_clause_count": len(deep.get("clauses", [])),
                                         "donor_frame_count": len(native.get("frames", [])),
                                         "candidate_count": len(candidate_rows),
                                         "disagreements": native.get("parse_disagreements", [])}
        reference_results = _resolve_document_references(ctx, text, deep, native, source_id)
        deep["contextual_reference_resolution"] = reference_results
        for frame in deep.get("clauses", []):
            subject_terms = _tokens(frame.get("subject", ""))
            ranked = []
            for candidate in activated:
                label_terms = _tokens(candidate.get("label", ""))
                overlap = len(subject_terms & label_terms) / max(1, len(subject_terms | label_terms))
                score = overlap + (0.25 if candidate.get("domain_match") else 0.0) + (0.25 if candidate.get("match_basis") == "exact_label_or_alias" else 0.0)
                if score > 0:
                    ranked.append({"record_id": candidate["record_id"], "label": candidate["label"], "score": round(score, 4), "domain_match": candidate["domain_match"], "definition": candidate.get("definition", "")})
            ranked.sort(key=lambda x: -x["score"])
            decisive = len(ranked) == 1 or len(ranked) > 1 and ranked[0]["score"] >= ranked[1]["score"] + 0.2
            frame["memory_interpretations"] = {"candidates": ranked[:5], "selected_candidate_id": ranked[0]["record_id"] if ranked and decisive else "", "status": "candidate_selected" if ranked and decisive else "ambiguous" if ranked else "no_memory_match", "truth_effect": False}
            phrase = " ".join(str(frame.get(k, "")) for k in ("subject", "predicate", "object"))
            frame["active_context_record_ids"] = [x["record_id"] for x in context_packet
                if x.get("record_id") and _tokens(str(x.get("label", "")) + " " + str(x.get("definition", "")) + " " + str(x.get("content", ""))) & _tokens(phrase)][:12]
        analysis["linguistic_parse"] = deep
        structures = ctx.store.list_nodes("LearnedLinguisticStructure", 200)
        reused = []
        for prop in analysis["proposition_candidates"]:
            phrase = " ".join(str(prop.get(k, "")) for k in ("subject", "predicate", "object"))
            context_ids = [x["record_id"] for x in context_packet
                if x.get("record_id") and _tokens(str(x.get("label", "")) + " " + str(x.get("definition", "")) + " " + str(x.get("content", ""))) & _tokens(phrase)][:12]
            prop["context"] = {**prop.get("context", {}), "activated_concepts": activated[:10],
                "active_context_record_ids": context_ids,
                "contextual_reference_results": reference_results,
                "active_memory_used": bool(activated or context_ids), "domain_context": domain}
            prop["context"]["retrieved_linguistic_structures"] = []
            for structure in structures:
                p = structure.get("payload", {})
                if p.get("predicate") == prop.get("predicate") and p.get("language") == prop.get("language") and p.get("domain") in {domain, "unknown"}:
                    reused.append(structure["id"])
                    prop["context"]["retrieved_linguistic_structures"].append(structure["id"])
        signature_matches = []
        for observed in deep.get("structures", []):
            for structure in structures:
                learned = structure.get("payload", {})
                if learned.get("signature") == observed.get("signature") and learned.get("language") == observed.get("language"):
                    signature_matches.append({"structure_id": structure["id"], "frame_id": observed["frame_id"], "status": learned.get("generalization_status", "OBSERVED")})
        analysis["memory_activation"] = {"candidate_count": len(activated), "candidates": activated,
            "context_packet": context_packet, "context_record_count": len(context_packet),
            "learned_structures_retrieved": sorted(set(reused)), "structural_matches": signature_matches,
            "contextual_reference_results": reference_results, "truth_effect": False}
        ctx.store.save_event("semantics.memory_activated", {"source_id": source_id, "domain": domain,
            "candidate_ids": [x["record_id"] for x in activated],
            "context_record_ids": [x["record_id"] for x in context_packet],
            "structure_ids": sorted(set(reused)),
            "reference_candidate_count": sum(len(x.get("bindings", [])) for x in reference_results)})
        return {"analysis": analysis, "activated_concepts": activated, "context_packet": context_packet,
            "learned_structure_ids": sorted(set(reused)), "status": analysis["status"],
            "limitations": ["Memory activation supplies contextual candidates and does not force identity or semantic resolution.", *analysis.get("limitations", [])]}

    def observe_structure(ctx, data):
        candidate = data.get("candidate", {})
        pid = str(data.get("proposition_id", ""))
        source_id = str(data.get("source_id", ""))
        if not candidate or not pid or ctx.store.node_kind(pid) != "semantic_proposition":
            return {"status": "not_recorded", "reason": "A persisted proposition and parsed structure are required."}
        language = str(candidate.get("language", "und"))
        predicate = str(candidate.get("predicate", ""))
        domain = str(data.get("domain", "unknown"))
        structure_id = stable_identifier("worldgraph.v016.learned_syntax", language, domain, predicate, candidate.get("relation_type", ""))
        prior = ctx.store.get_node(structure_id)
        payload = dict(prior.get("payload", {})) if prior else {}
        examples = list(payload.get("examples", []))
        if pid not in {x.get("proposition_id") for x in examples}:
            examples.append({"proposition_id": pid, "source_id": source_id, "locator": candidate.get("source_locator", ""), "source_sentence_sha256": candidate.get("source_sentence_sha256", ""), "subject_role": "left_argument", "predicate": predicate, "object_role": "right_argument", "conditions": candidate.get("conditions", []), "parse_status": candidate.get("parse_status", "candidate")})
        payload.update({"language": language, "domain": domain, "predicate": predicate, "relation_type": candidate.get("relation_type"), "pattern_origin": "observed_from_v0.15_supported_parse", "examples": examples, "observation_count": len(examples), "generalization_status": "observed_candidate" if len(examples) == 1 else "repeated_candidate", "validated_for_unseen_forms": False, "runtime_code_mutation": False})
        ctx.store.put_node({"id": structure_id, "label": f"Observed clause structure: {language}/{predicate}", "payload": payload, "context": {"domain": domain, "epistemic_status": "candidate", "provenance_ids": sorted({x.get("source_id", "") for x in examples if x.get("source_id")})}}, "LearnedLinguisticStructure")
        ctx.store.put_edge(RelationRecord(id=stable_identifier("worldgraph.v016.structure_example", structure_id, pid), subject_id=structure_id, object_id=pid, participants=[structure_id, pid], predicate="OBSERVED_AS_LINGUISTIC_STRUCTURE", semantic={"example_count": len(examples)}, epistemic_status="candidate", provenance_ids=[source_id] if source_id else [], context={"generalization_claimed": False}))
        ctx.store.save_event("language.structure_observed", {"structure_id": structure_id, "proposition_id": pid, "source_id": source_id, "observation_count": len(examples)})
        return {"status": "observed_candidate", "structure_id": structure_id, "observation_count": len(examples), "reused_for_new_form": False, "generalization_claimed": False}

    def learn(ctx, data):
        source_id = str(data.get("source_id", ""))
        analysis = interpret(ctx, data)["analysis"]
        observed = []
        for candidate in analysis.get("proposition_candidates", []):
            pid = stable_identifier("worldgraph.v015.semantic_proposition", source_id, candidate["source_sentence_sha256"], candidate["subject"].casefold(), candidate["predicate"], candidate["object"].casefold())
            if ctx.store.node_kind(pid) == "semantic_proposition":
                observed.append(observe_structure(ctx, {"source_id": source_id, "domain": data.get("domain", "unknown"), "candidate": candidate, "proposition_id": pid}))
        return {"status": "observed" if observed else "no_persisted_examples", "structures": observed, "unresolved": analysis.get("unresolved_sentences", []), "limitations": ["The operation records and retrieves structures emitted by the current bounded parser; it does not infer a new parser production from one example."]}

    def learn_composition(ctx, data):
        source_id = str(data.get("source_id", ""))
        parsed = data.get("parse_result") or interpret(ctx, data)["analysis"].get("linguistic_parse", {})
        results = []
        for observed in parsed.get("structures", []):
            signature = observed.get("signature", "")
            if not signature:
                continue
            sid = stable_identifier("worldgraph.v017.syntax_template", observed.get("language"), data.get("domain", "unknown"), signature)
            prior = ctx.store.get_node(sid)
            payload = dict(prior.get("payload", {})) if prior else {"language": observed.get("language"), "domain": data.get("domain", "unknown"), "signature": signature, "examples": [], "generalization_status": "OBSERVED"}
            examples = payload.setdefault("examples", [])
            valid_source_id = source_id if ctx.store.node_kind(source_id) == "source" else ""
            if not any(x.get("sentence_sha256") == observed.get("sentence_sha256") and x.get("source_id") == valid_source_id for x in examples):
                clause = next((x for x in parsed.get("clauses", []) if x.get("frame_id") == observed.get("frame_id")), {})
                examples.append({"source_id": valid_source_id, "source_identity_verified": bool(valid_source_id), "frame_id": observed.get("frame_id"), "sentence_sha256": observed.get("sentence_sha256"), "locator": observed.get("source_locator"), "predicate_lemma": clause.get("predicate", "")})
            distinct_sources = sorted({x.get("source_id") for x in examples if x.get("source_id")})
            payload.update({"examples": examples[-100:], "distinct_source_count": len(distinct_sources), "generalization_status": "GENERALIZED_CANDIDATE" if len(distinct_sources) >= 3 else "CANDIDATE" if len(examples) >= 2 else "OBSERVED", "runtime_code_mutation": False, "lexical_content_excluded": True})
            ctx.store.put_node({"id": sid, "label": f"Dependency template {observed.get('language')}:{signature}", "payload": payload, "context": {"epistemic_status": "candidate", "domain": payload["domain"], "source_ids": distinct_sources}}, "LearnedLinguisticStructure")
            results.append({"structure_id": sid, "signature": signature, "status": payload["generalization_status"], "example_count": len(examples), "distinct_source_count": len(distinct_sources)})
        ctx.store.save_event("language.compositional_structures_learned", {"source_id": source_id, "structures": results})
        return {"status": "learned_candidates" if results else "no_structures", "structures": results, "parser_training_claimed": False}

    def compose(ctx, data):
        from .cognitive_synthesis_v020 import compose_propositions_v020
        return compose_propositions_v020(ctx, data)

    def transform(ctx, data):
        source_id = str(data.get("record_id", ""))
        record = ctx.store.get_node(source_id)
        if not record:
            raise ValueError("transformation requires a persisted source record")
        operation = str(data.get("operation", "condense"))
        if operation == "condense":
            result = {k: record.get(k) for k in ("id", "subject", "predicate", "object_value", "relation_type", "conditions", "polarity", "modality", "quantifier", "domain", "source_id", "epistemic_status", "context") if k in record}
            lost = sorted(set(record) - set(result))
            target = "semantic_proposition_view"
            reversible = not lost
        elif operation == "realize":
            if ctx.store.node_kind(source_id) != "semantic_proposition":
                raise ValueError("realize only accepts a persisted semantic proposition")
            result = {"text": _realize(record), "proposition_id": source_id, "source_id": record.get("source_id"), "conditions": record.get("conditions", []), "epistemic_status": record.get("epistemic_status", "candidate")}
            lost = []
            target = "natural_language_view"
            reversible = False
        else:
            raise ValueError("supported operations are condense and realize; other transforms need explicit validated rules")
        tid = stable_identifier("worldgraph.v016.transformation", source_id, operation, result)
        transformed = {"id": tid, "label": f"{operation} transformation of {source_id}", "payload": {"source_record_id": source_id, "target_representation": target, "operation": operation, "result": result, "conditions": record.get("conditions", []), "information_lost": lost, "reversible": reversible}, "context": {"epistemic_status": "derived_representation", "provenance_ids": record.get("provenance_ids", [record.get("source_id", "")])}}
        ctx.store.put_node(transformed, "knowledge_transformation")
        ctx.store.save_event("knowledge.transformed", {"transformation_id": tid, "source_record_id": source_id, "operation": operation, "information_lost": lost})
        return {"status": "transformed", "transformation": transformed, "result": result, "reversible": reversible, "information_lost": lost}

    def points(ctx, data):
        observation_ids = list(dict.fromkeys(data.get("observation_ids", [])))
        axes = data.get("axes") or []
        if not observation_ids or not axes:
            raise ValueError("point-cloud construction requires observations and named axes")
        made = []
        for oid in observation_ids:
            obs = ctx.store.get_node(oid)
            if not obs or ctx.store.node_kind(oid) != "observation":
                raise ValueError(f"Not a persisted observation: {oid}")
            attrs = obs.get("attributes", {})
            coords, dimensions = {}, {}
            for axis in axes:
                value = attrs.get(axis)
                if not isinstance(value, dict) or not isinstance(value.get("value"), (int, float)) or not value.get("unit"):
                    break
                coords[axis] = float(value["value"])
                dimensions[axis] = {"unit": str(value["unit"]), "dimension": value.get("dimension", "unknown"), "frame": value.get("frame", "")}
            if len(coords) != len(axes):
                continue
            result = registry.invoke("native_memory.record", ctx, {"id": stable_identifier("worldgraph.v016.observation_point", oid, axes), "category": "point", "label": obs.get("observation_type", "Observation point"), "referenced_ids": [oid], "provenance_ids": obs.get("provenance_ids", [obs.get("source_id", "")]), "epistemic_status": "observed", "context": {"source_id": obs.get("source_id"), "observation_id": oid, "evaluation_data": obs.get("context", {}).get("evaluation_data", "")}, "payload": {"coordinates": coords, "dimensions": dimensions, "space_id": str(data.get("space_id", "declared_observation_space")), "axes": axes, "point_origin": "real_persisted_observation" if not obs.get("context", {}).get("evaluation_data") else "controlled_fixture"}})
            made.append(result)
        return {"status": "constructed" if made else "no_compatible_observations", "point_ids": [x["id"] for x in made], "count": len(made), "synthetic_data_used": False, "limitations": [] if made else ["No observation had a numeric value and declared unit for every requested axis."]}

    def execute_method(ctx, data):
        # The executor accepts only named native operations; source text is never run.
        operation = str(data.get("operation", ""))
        if operation == "math.parse":
            expression = str(data.get("expression", ""))
            variables, tree = _parse_equation(expression)
            result = {"variables": variables, "syntax_tree": tree, "evaluated": False, "verified": False}
        elif operation == "graph.lookup":
            result = {"items": ctx.store.search(str(data.get("query", "")), limit=max(1, min(int(data.get("limit", 10)), 50))), "truth_effect": False}
        else:
            raise ValueError("method executor supports only registered native operations: math.parse, graph.lookup")
        execution_id = stable_identifier("worldgraph.v016.method_execution", operation, data)
        record = {"id": execution_id, "label": f"Executed native operation {operation}", "payload": {"operation": operation, "inputs": {k: v for k, v in data.items() if k != "operation"}, "result": result, "execution_status": "executed_not_validated", "external_instructions_executed": False}, "context": {"epistemic_status": "computed", "created_at": utc_now()}}
        ctx.store.put_node(record, "method_execution")
        ctx.store.save_event("method.native_operation_executed", {"execution_id": execution_id, "operation": operation})
        return {"status": "executed_not_validated", "execution": record, "result": result}

    def adaptive_acquire(ctx, data):
        gap = str(data.get("gap", "")).strip()
        if not gap:
            raise ValueError("An explicit knowledge gap is required")
        objective = str(data.get("objective") or gap)
        domain = str(data.get("domain", "unknown"))
        allow = bool(data.get("allow_acquisition", False))
        request = {"objective": objective, "domain": domain, "context": {"gap": gap, **data.get("context", {})}, "start_record_ids": list(data.get("start_record_ids", [])), "allow_acquisition": allow, "source_limit": max(1, min(int(data.get("source_limit", 2)), 5)), "record_limit": max(10, min(int(data.get("record_limit", 50)), 200)), "operation_budget": max(1, min(int(data.get("operation_budget", 64)), 256)), "max_depth": max(1, min(int(data.get("max_depth", 3)), 5)), "max_runtime_seconds": max(5, min(int(data.get("max_runtime_seconds", 45)), 120))}
        result = registry.invoke("dynamic_exploration.run", ctx, request)
        resumed = interpret(ctx, {"text": objective, "domain": domain, "source_id": ""})
        progress = result.get("progress", {})
        resolved = bool(progress.get("gaps_before", 0) > progress.get("gaps_after", 0))
        record = {"id": stable_identifier("worldgraph.v017.adaptive_acquisition", ctx.request_id, objective, gap), "label": f"Adaptive acquisition: {gap[:100]}", "record_type": "adaptive_acquisition", "payload": {"gap": gap, "objective": objective, "domain": domain, "allow_acquisition": allow, "exploration_id": (result.get("plan") or {}).get("exploration_id"), "acquisition": result.get("acquisition", {}), "progress": progress, "resumed_context": resumed.get("analysis", {}).get("memory_activation", {}), "gap_resolved": resolved, "resolution_claim_limited_to_retrieval": True}, "context": {"epistemic_status": "observed_process", "resumable": True}}
        ctx.store.put_node(record, "adaptive_acquisition"); ctx.store.save_event("exploration.adaptive_acquisition", record["payload"] | {"record_id": record["id"]})
        return {"status": "acquired" if result.get("acquisition", {}).get("performed") else "planned_or_reused", "record": record, "exploration": result, "resumed_context": resumed, "gap_resolved": resolved, "note": "A reduction in retrieval gaps is operational progress, not proof that the question is scientifically resolved."}

    handlers = {
        "semantics.interpret_with_memory": interpret,
        "language.observe_structure": observe_structure,
        "language.learn_structure": learn,
        "language.learn_compositional_structure": learn_composition,
        "knowledge.compose": compose,
        "knowledge.transform": transform,
        "memory.construct_pointcloud": points,
        "method.execute_native": execute_method,
        "exploration.acquire_for_gap": adaptive_acquire,
    }
    descriptions = {
        "semantics.interpret_with_memory": "Interpret supported clauses after retrieving contextual candidates from the shared graph",
        "language.observe_structure": "Persist a provenance-linked observed syntax structure without changing parser code",
        "language.learn_structure": "Record and retrieve candidate structures from persisted supported analyses",
        "language.learn_compositional_structure": "Generalize dependency signatures across sourced parse examples without changing parser code",
        "knowledge.compose": "Compose persisted propositions only through shared identities or explicit typed links",
        "knowledge.transform": "Create a traceable restricted representation transformation with loss accounting",
        "memory.construct_pointcloud": "Construct native point records only from real persisted numeric observations with declared units",
        "method.execute_native": "Execute an allowlisted native operation, never instructions extracted from documents",
        "exploration.acquire_for_gap": "Turn an explicit knowledge gap into a resumable dynamic exploration, acquiring only when request authorization is true",
    }
    for name, handler in handlers.items():
        registry.register(CapabilityDescriptor(name=name, version="0.16", description=descriptions[name]), handler)
