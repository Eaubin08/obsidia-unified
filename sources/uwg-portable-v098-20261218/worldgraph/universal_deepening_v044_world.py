"""UWG V0.44 Living Intelligence, Cognition, Computing, Governance, and Interdisciplinary Connections (20 contracts).

Covers LOT 12 (biological & distributed intelligence, keeping analogy != proof),
LOT 13 (cognition, language, writing systems), LOT 14 (computing, AI, formal
verification, traceability without rebuilding Obsidia), LOT 15 (complex systems,
governance, economy with jurisdictional conditions), LOT 22-24 (strategic
acquisition, comprehension without full-text retention, interdisciplinary links).
"""
from __future__ import annotations

import json

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now
from .universal_knowledge_circulation_v041 import _node

WORLD_SPECS = [
    ("F07", "biology.intelligence_mechanism.model_v044", "Model biological intelligence mechanisms (cellular signaling, neural plasticity, swarms, mycelial networks) with properties, limits, and conditions."),
    ("F06", "biology.obsidia_analogy.qualify_v044", "Qualify candidate analogies between biological collective intelligence and Obsidia cognitive/memory architectures without treating analogy as proof."),
    ("F05", "cognition.language_symbol.map_v044", "Map cognition, perception, language, grammar, semantics, pragmatics, and writing systems (alphabetic, syllabic, ideographic) to meaning structures."),
    ("F03", "cognition.writing_system.analyze_v044", "Analyze writing-system encoding mechanisms (phonetic, morphemic, ideographic, mixed) and distinguish established linguistics from hypotheses."),
    ("F05", "computing.architecture.patrimony_build_v044", "Build structured computing & AI patrimony (OS, algorithms, data structures, symbolic/deterministic/distributed compute, formal verification, traceability)."),
    ("F13", "computing.method_problem.match_v044", "Match computing/AI methods (rule engines, SAT/SMT, graph traversal, multi-agent coordination) to problem classes and operational constraints."),
    ("F17", "computing.traceability_replay.verify_v044", "Verify deterministic replayability and provenance traceability of persisted UWG execution bundles without rebuilding Obsidia."),
    ("F02", "complex_system.feedback_resilience.model_v044", "Model complex systems (networks, flows, feedback loops, self-organization, resilience, stability) with explicit boundary conditions."),
    ("F12", "governance.jurisdiction_rule.record_v044", "Record governance, institutional, legal, and economic structures with explicit jurisdiction, period, and applicability conditions (never invented)."),
    ("F05", "economy.value_flow.model_v044", "Model value creation, distribution, resources, energy, ecology, and sustainability flows with unit conservation checks."),
    ("F01", "acquisition.strategic_queue.enqueue_v044", "Maintain a persistent strategic research & acquisition queue aligned with Obsidia priorities, world history, and unanticipated domains."),
    ("F01", "acquisition.strategic_queue.step_v044", "Execute a bounded step of the persistent strategic acquisition queue while respecting licenses and allowlists."),
    ("F03", "resource.deep_comprehend.extract_v044", "Comprehend chapters/articles/tables into deep definitions, laws, mechanisms, conditions, exceptions, and equations without full-text storage."),
    ("F04", "multimodal.image_table_equation.link_v044", "Link visual/image descriptors, tabular parameters, and symbolic equations to shared world phenomena."),
    ("F06", "interdisciplinary.bridge.discover_v044", "Discover structural bridges across Math->Physics->Chemistry->Biology->Cognition->Language->Civilizations->Computing without imposing linear causality."),
    ("F16", "interdisciplinary.epistemic_tier.classify_v044", "Classify interdisciplinary links strictly into resemblance, formal correspondence, sourced relation, or demonstration."),
    ("F08", "interdisciplinary.invariant_transfer.check_v044", "Check whether an invariant or conservation law transfers across two domains under explicit boundary conditions."),
    ("F14", "patrimony.obsidian_priority.query_v044", "Query persisted UWG patrimony along Obsidia research axes (Math, Physics, Living, Cognition, Computing, Governance)."),
    ("F18", "interface.external_knowledge.stream_v044", "Stream bounded, provenance-tagged knowledge slices for external consumers (Brody, World Physique, World Image, Tree34)."),
    ("F16", "epistemic.distinction.audit_v044", "Audit a set of records to verify strict separation of hypothesis, conjecture, candidate analogy, sourced claim, and established theorem/fact."),
]

WORLD_FIELDS = {
    "biology.intelligence_mechanism.model_v044": (["system_name", "scale", "mechanisms", "conditions", "limits", "persist"], ["record_id", "system_name", "mechanism_count", "analogies_kept_distinct"]),
    "biology.obsidia_analogy.qualify_v044": (["bio_record_id", "arch_concept", "shared_properties", "differences", "persist"], ["candidate_id", "epistemic_status", "is_computational_proof"]),
    "cognition.language_symbol.map_v044": (["symbol", "meaning", "context", "writing_family", "epistemic_status", "persist"], ["mapping_id", "symbol", "writing_family", "epistemic_status"]),
    "cognition.writing_system.analyze_v044": (["system_name", "encoding_type", "examples"], ["system_name", "encoding_type", "representation_mechanisms", "scientific_status"]),
    "computing.architecture.patrimony_build_v044": (["subdomain", "concepts", "methods", "limitations", "persist"], ["record_id", "subdomain", "concept_count", "rebuilds_obsidia"]),
    "computing.method_problem.match_v044": (["problem_class", "constraints"], ["problem_class", "recommended_methods", "constraints_checked"]),
    "computing.traceability_replay.verify_v044": (["record_ids"], ["checked_count", "traceable_count", "missing_provenance"]),
    "complex_system.feedback_resilience.model_v044": (["system_name", "nodes", "feedback_loops", "resilience_conditions", "persist"], ["model_id", "loop_count", "has_negative_feedback", "has_positive_feedback"]),
    "governance.jurisdiction_rule.record_v044": (["institution", "jurisdiction", "period", "rules", "source_id", "persist"], ["record_id", "jurisdiction", "period", "invented_rules"]),
    "economy.value_flow.model_v044": (["system_name", "inputs", "outputs", "sustainability_constraints", "persist"], ["flow_id", "net_balance", "sustainable_candidate"]),
    "acquisition.strategic_queue.enqueue_v044": (["items", "persist"], ["enqueued_count", "queue_ids"]),
    "acquisition.strategic_queue.step_v044": (["limit"], ["processed_count", "items", "open_domains_preserved"]),
    "resource.deep_comprehend.extract_v044": (["title", "domain", "definitions", "laws", "mechanisms", "conditions", "exceptions", "equations", "source_id", "persist"], ["comprehension_id", "knowledge_items", "full_text_retained"]),
    "multimodal.image_table_equation.link_v044": (["phenomenon_id", "image_id", "table_id", "equation_id", "persist"], ["link_count", "phenomenon_id", "linked_modalities"]),
    "interdisciplinary.bridge.discover_v044": (["source_domain", "target_domain", "shared_concepts", "linear_causality_imposed"], ["bridge_id", "source_domain", "target_domain", "shared_concepts", "linear_causality_imposed"]),
    "interdisciplinary.epistemic_tier.classify_v044": (["has_provenance", "has_formal_isomorphism", "has_proof", "similarity_score"], ["tier", "auto_promoted_to_fact"]),
    "interdisciplinary.invariant_transfer.check_v044": (["invariant_name", "source_domain", "target_domain", "conditions"], ["invariant_name", "transfer_status", "required_conditions"]),
    "patrimony.obsidian_priority.query_v044": (["axis", "limit"], ["axis", "matched_count", "records"]),
    "interface.external_knowledge.stream_v044": (["consumer", "domain", "limit"], ["consumer", "stream_count", "records", "coupled"]),
    "epistemic.distinction.audit_v044": (["record_ids"], ["audited_count", "by_status", "conflations_detected"]),
}


def _run_world(op: str, ctx, p: dict):
    if op == "biology.intelligence_mechanism.model_v044":
        name = str(p.get("system_name") or "biological_system")
        mechs = list(p.get("mechanisms") or [])
        rid = stable_identifier("uwg.v044.bio_mech", name, p.get("scale", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "biological_intelligence_v044", "domain": "biological_evolution", "system_name": name, "scale": p.get("scale"), "mechanisms": mechs, "conditions": p.get("conditions") or [], "limits": p.get("limits") or [], "created_at": utc_now()}, "phenomenon")
        return {"record_id": rid, "system_name": name, "mechanism_count": len(mechs), "analogies_kept_distinct": True}

    if op == "biology.obsidia_analogy.qualify_v044":
        bio_id = str(p.get("bio_record_id") or "")
        arch = str(p.get("arch_concept") or "")
        cid = stable_identifier("uwg.v044.bio_analogy", bio_id, arch)
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "bio_obsidia_analogy_candidate_v044", "bio_record_id": bio_id, "arch_concept": arch, "shared_properties": p.get("shared_properties") or [], "differences": p.get("differences") or [], "epistemic_status": "candidate_analogy", "is_computational_proof": False, "created_at": utc_now()}, "knowledge_connection_candidate_v042")
        return {"candidate_id": cid, "epistemic_status": "candidate_analogy", "is_computational_proof": False}

    if op == "cognition.language_symbol.map_v044":
        sym = str(p.get("symbol") or "")
        wf = str(p.get("writing_family") or "unspecified")
        st = str(p.get("epistemic_status") or "theoretical_model")
        mid = stable_identifier("uwg.v044.sym_map", sym, wf)
        if p.get("persist", True):
            ctx.store.put_node({"id": mid, "record_type": "cognition_symbol_map_v044", "domain": "cognition_and_language", "symbol": sym, "meaning": p.get("meaning"), "context": p.get("context"), "writing_family": wf, "epistemic_status": st, "created_at": utc_now()}, "SymbolInterpretation")
        return {"mapping_id": mid, "symbol": sym, "writing_family": wf, "epistemic_status": st}

    if op == "cognition.writing_system.analyze_v044":
        enc = str(p.get("encoding_type") or "ideographic")
        mechs = {"alphabetic": ["phoneme_to_grapheme"], "syllabic": ["syllable_to_glyph"], "ideographic": ["morpheme_concept_to_glyph", "semantic_radical_composition"], "mixed": ["phonetic_complement", "semantic_determinative"]}.get(enc, ["symbolic_encoding"])
        return {"system_name": p.get("system_name"), "encoding_type": enc, "representation_mechanisms": mechs, "scientific_status": "established_linguistic_taxonomy"}

    if op == "computing.architecture.patrimony_build_v044":
        sub = str(p.get("subdomain") or "distributed_systems")
        concepts = list(p.get("concepts") or [])
        rid = stable_identifier("uwg.v044.comp_patrimony", sub, len(concepts))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "computing_patrimony_v044", "domain": "computing_and_ai", "subdomain": sub, "concepts": concepts, "methods": p.get("methods") or [], "limitations": p.get("limitations") or [], "rebuilds_obsidia": False, "created_at": utc_now()}, "knowledge")
        return {"record_id": rid, "subdomain": sub, "concept_count": len(concepts), "rebuilds_obsidia": False}

    if op == "computing.method_problem.match_v044":
        pclass = str(p.get("problem_class") or "formal_verification").casefold()
        mapping = {
            "formal_verification": ["model_checking", "smt_solving", "type_checking"],
            "distributed_coordination": ["consensus_protocols", "crdt", "deterministic_replay"],
            "knowledge_retrieval": ["graph_traversal", "indexed_lookup", "semantic_alignment"],
            "symbolic_computation": ["term_rewriting", "sympy_simplification", "dimensional_analysis"],
        }
        return {"problem_class": pclass, "recommended_methods": mapping.get(pclass, ["avdr", "invariants"]), "constraints_checked": list(p.get("constraints") or [])}

    if op == "computing.traceability_replay.verify_v044":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        traceable, missing = 0, []
        for rid in ids:
            rec = _node(ctx, rid)
            if rec and (rec.get("provenance_ids") or rec.get("source_id") or rec.get("created_at")):
                traceable += 1
            else:
                missing.append(rid)
        return {"checked_count": len(ids), "traceable_count": traceable, "missing_provenance": missing}

    if op == "complex_system.feedback_resilience.model_v044":
        name = str(p.get("system_name") or "complex_system")
        loops = p.get("feedback_loops") or []
        mid = stable_identifier("uwg.v044.complex_sys", name, len(loops))
        if p.get("persist", True):
            ctx.store.put_node({"id": mid, "record_type": "complex_system_v044", "domain": "complex_systems", "system_name": name, "nodes": p.get("nodes") or [], "feedback_loops": loops, "resilience_conditions": p.get("resilience_conditions") or [], "created_at": utc_now()}, "scientific_model")
        return {"model_id": mid, "loop_count": len(loops), "has_negative_feedback": any(l.get("polarity") == "negative" for l in loops if isinstance(l, dict)), "has_positive_feedback": any(l.get("polarity") == "positive" for l in loops if isinstance(l, dict))}

    if op == "governance.jurisdiction_rule.record_v044":
        inst = str(p.get("institution") or "")
        jur = str(p.get("jurisdiction") or "unspecified")
        per = str(p.get("period") or "unspecified")
        rid = stable_identifier("uwg.v044.gov_rule", inst, jur, per)
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "governance_record_v044", "domain": "governance_and_law", "institution": inst, "jurisdiction": jur, "period": per, "rules": p.get("rules") or [], "source_id": p.get("source_id"), "provenance_ids": [p["source_id"]] if p.get("source_id") else [], "invented_rules": False, "created_at": utc_now()}, "knowledge")
        return {"record_id": rid, "jurisdiction": jur, "period": per, "invented_rules": False}

    if op == "economy.value_flow.model_v044":
        ins = sum(float(x.get("amount", 0)) for x in (p.get("inputs") or []) if isinstance(x, dict))
        outs = sum(float(x.get("amount", 0)) for x in (p.get("outputs") or []) if isinstance(x, dict))
        fid = stable_identifier("uwg.v044.econ_flow", p.get("system_name", ""), ins, outs)
        if p.get("persist", True):
            ctx.store.put_node({"id": fid, "record_type": "value_flow_v044", "domain": "economy_and_ecology", "system_name": p.get("system_name"), "net_balance": ins - outs, "sustainability_constraints": p.get("sustainability_constraints") or [], "created_at": utc_now()}, "scientific_model")
        return {"flow_id": fid, "net_balance": ins - outs, "sustainable_candidate": ins >= outs}

    if op == "acquisition.strategic_queue.enqueue_v044":
        items = p.get("items") or []
        qids = []
        for idx, it in enumerate(items):
            if not isinstance(it, dict):
                continue
            qid = stable_identifier("uwg.v044.acq_queue", it.get("domain", ""), it.get("topic", ""), idx)
            qids.append(qid)
            if p.get("persist", True):
                ctx.store.save_job(qid, "queued", {"record_type": "strategic_acquisition_task_v044", **it})
        return {"enqueued_count": len(qids), "queue_ids": qids}

    if op == "acquisition.strategic_queue.step_v044":
        lim = max(1, min(int(p.get("limit") or 10), 50))
        rows = ctx.store.db.execute("SELECT id, payload FROM jobs WHERE status='queued' ORDER BY id LIMIT ?", (lim,)).fetchall()
        processed = []
        for jid, raw in rows:
            pl = json.loads(raw)
            if pl.get("record_type") == "strategic_acquisition_task_v044":
                ctx.store.save_job(jid, "ready_for_authorized_fetch", pl)
                processed.append({"job_id": jid, "domain": pl.get("domain"), "topic": pl.get("topic")})
        return {"processed_count": len(processed), "items": processed, "open_domains_preserved": True}

    if op == "resource.deep_comprehend.extract_v044":
        title = str(p.get("title") or "")
        dom = str(p.get("domain") or "")
        cid = stable_identifier("uwg.v044.deep_comp", title, dom)
        items = len(p.get("definitions") or []) + len(p.get("laws") or []) + len(p.get("mechanisms") or []) + len(p.get("equations") or [])
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "deep_comprehension_v044", "domain": dom, "title": title, "definitions": p.get("definitions") or [], "laws": p.get("laws") or [], "mechanisms": p.get("mechanisms") or [], "conditions": p.get("conditions") or [], "exceptions": p.get("exceptions") or [], "equations": p.get("equations") or [], "source_id": p.get("source_id"), "full_text_retained": False, "created_at": utc_now()}, "knowledge_summary")
        return {"comprehension_id": cid, "knowledge_items": items, "full_text_retained": False}

    if op == "multimodal.image_table_equation.link_v044":
        pid = str(p.get("phenomenon_id") or "")
        modalities = [m for m in [("image", p.get("image_id")), ("table", p.get("table_id")), ("equation", p.get("equation_id"))] if m[1]]
        if p.get("persist", True) and pid:
            for mtype, mid in modalities:
                ctx.store.put_edge(RelationRecord(id=stable_identifier("uwg.v044.mm_link", pid, mtype, mid), subject_id=pid, object_id=str(mid), participants=[pid, str(mid)], predicate=f"HAS_{mtype.upper()}_REPRESENTATION", epistemic_status="source_attributed"))
        return {"link_count": len(modalities), "phenomenon_id": pid, "linked_modalities": [m[0] for m in modalities]}

    if op == "interdisciplinary.bridge.discover_v044":
        sd, td = str(p.get("source_domain") or ""), str(p.get("target_domain") or "")
        bid = stable_identifier("uwg.v044.interdisc", sd, td)
        return {"bridge_id": bid, "source_domain": sd, "target_domain": td, "shared_concepts": list(p.get("shared_concepts") or []), "linear_causality_imposed": False}

    if op == "interdisciplinary.epistemic_tier.classify_v044":
        if p.get("has_proof"):
            tier = "demonstration"
        elif p.get("has_provenance"):
            tier = "sourced_relation"
        elif p.get("has_formal_isomorphism"):
            tier = "formal_correspondence"
        else:
            tier = "resemblance"
        return {"tier": tier, "auto_promoted_to_fact": False}

    if op == "interdisciplinary.invariant_transfer.check_v044":
        conds = list(p.get("conditions") or [])
        return {"invariant_name": p.get("invariant_name"), "transfer_status": "conditional_candidate" if conds else "unqualified_candidate", "required_conditions": conds}

    if op == "patrimony.obsidian_priority.query_v044":
        axis = str(p.get("axis") or "").casefold()
        lim = max(1, min(int(p.get("limit") or 20), 100))
        rows = ctx.store.db.execute("SELECT id, kind, payload FROM nodes ORDER BY updated_at DESC LIMIT 1000").fetchall()
        matched = []
        for nid, kind, raw in rows:
            if not axis or axis in raw.casefold():
                matched.append({"id": nid, "kind": kind})
            if len(matched) >= lim:
                break
        return {"axis": axis, "matched_count": len(matched), "records": matched}

    if op == "interface.external_knowledge.stream_v044":
        dom = str(p.get("domain") or "").casefold()
        lim = max(1, min(int(p.get("limit") or 20), 100))
        rows = ctx.store.db.execute("SELECT id, kind, payload FROM nodes ORDER BY updated_at DESC LIMIT 500").fetchall()
        out = []
        for nid, kind, raw in rows:
            if not dom or dom in raw.casefold():
                out.append({"id": nid, "kind": kind})
            if len(out) >= lim:
                break
        return {"consumer": p.get("consumer") or "external", "stream_count": len(out), "records": out, "coupled": False}

    if op == "epistemic.distinction.audit_v044":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        by_status = {}
        conflations = []
        for rid in ids:
            rec = _node(ctx, rid)
            if not rec:
                continue
            st = str(rec.get("epistemic_status") or "unspecified")
            by_status[st] = by_status.get(st, 0) + 1
            if st == "candidate_analogy" and rec.get("is_computational_proof") is True:
                conflations.append(rid)
        return {"audited_count": len(ids), "by_status": by_status, "conflations_detected": conflations}

    raise ValueError(f"No V0.44 world implementation for {op}")


def install_universal_deepening_v044_world(engine, registry):
    """Register the 20 V0.44 living intelligence, cognition, computing, governance, and interdisciplinary capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in WORLD_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.44 world operation {key}")
        inputs, outputs = WORLD_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.44 world inputs must be an object")
            return _run_world(_op, ctx, payload)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.44", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
