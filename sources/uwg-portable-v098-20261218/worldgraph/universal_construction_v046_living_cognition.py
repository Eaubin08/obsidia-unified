"""UWG V0.46 Living Intelligence, Cognition, Language & Symbolism (20 contracts).

Covers LOT 4 (biological/spatial/associative/procedural memory, plasticity,
learning, navigation, perception, ants/bees/swarms/termites, collective
intelligence, self-organization, biological networks, distributed systems,
emergence, feedbacks, stability, resilience without analogy=proof) and LOT 5
(language, grammar, semantics, symbols, ancient & Chinese writing systems,
classification, knowledge transmission without rebuilding Brody Linguistique).
"""
from __future__ import annotations

import json

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now

LC46_SPECS = [
    ("F07", "living.memory_subsystem.model_v046", "Model biological memory subsystems (spatial, associative, procedural, working) with mechanisms, substrates, and limits."),
    ("F07", "living.plasticity_learning.model_v046", "Model synaptic/behavioral plasticity, Hebbian/reinforcement learning, and consolidation conditions."),
    ("F07", "living.navigation_perception.model_v046", "Model biological navigation and perception (path integration, landmarks, magnetoreception, chemotaxis)."),
    ("F07", "living.swarm_colony.model_v046", "Model collective behavior in ants, bees, termites, and mycelial/biological networks with local interaction rules."),
    ("F02", "living.emergence_stability.analyze_v046", "Analyze feedback loops, self-organization, stability, and resilience in biological/distributed systems."),
    ("F06", "living.obsidia_structural.correspond_v046", "Identify structural correspondences between living distributed mechanisms and Obsidia architectures without claiming computational proof."),
    ("F16", "living.analogy_boundary.enforce_v046", "Enforce explicit separation between biological analogy and formal computational proof."),
    ("F05", "language.grammar_semantics.model_v046", "Model linguistic structures (syntax, morphology, compositional semantics, pragmatics) without rebuilding Brody Linguistique."),
    ("F05", "language.ancient_scripts.acquire_v046", "Build substantive knowledge on ancient writing systems (cuneiform, Egyptian hieroglyphs, Linear B, Brahmi, Maya)."),
    ("F05", "language.chinese_writing.analyze_v046", "Analyze Chinese writing system mechanisms (pictographs, ideographs, compound ideographs, phono-semantic radicals, six-script taxonomy)."),
    ("F06", "symbol.context_concept.link_v046", "Link symbols, contexts, concepts, structures, meanings, and representations via typed graph relations."),
    ("F08", "symbol.representation.compare_v046", "Compare how different symbolic and writing systems encode phonetic vs semantic/morphemic information."),
    ("F05", "cognition.classification_system.build_v046", "Build and compare historical/cognitive classification systems and taxonomies."),
    ("F11", "cognition.knowledge_transmission.trace_v046", "Trace how knowledge is transmitted across oral, manuscript, print, and digital media with fidelity/loss conditions."),
    ("F03", "language.meaning_structure.extract_v046", "Extract symbol-concept-meaning triples and contextual conditions from linguistic records."),
    ("F04", "symbol.visual_ideographic.describe_v046", "Describe visual/ideographic radical compositions and structural invariants."),
    ("F13", "living.distributed_algorithm.abstract_v046", "Abstract candidate distributed-coordination rules (quorum, pheromone decay, local consensus) from living systems."),
    ("F14", "cognition.learning_path.catalog_v046", "Catalog biological and cognitive learning pathways and their prerequisites."),
    ("F17", "living_cognition.patrimony.capitalize_v046", "Capitalize living-intelligence and linguistic/symbolic syntheses in canonical form."),
    ("F18", "living_cognition.consumer.export_v046", "Export living-intelligence and symbol-system records for external consumers without coupling runtimes."),
]

LC46_FIELDS = {
    "living.memory_subsystem.model_v046": (["subsystem", "mechanisms", "substrates", "conditions", "limits", "source_id", "persist"], ["record_id", "subsystem", "analogy_is_proof"]),
    "living.plasticity_learning.model_v046": (["mechanism", "timescale", "conditions", "limits", "persist"], ["record_id", "mechanism"]),
    "living.navigation_perception.model_v046": (["organism_or_group", "modality", "cues", "limits", "persist"], ["record_id", "modality"]),
    "living.swarm_colony.model_v046": (["taxon", "local_rules", "emergent_behavior", "feedbacks", "limits", "persist"], ["record_id", "taxon", "bio_analogy_is_proof"]),
    "living.emergence_stability.analyze_v046": (["system_name", "positive_feedbacks", "negative_feedbacks", "resilience_factors"], ["system_name", "net_stabilizing", "resilience_score_heuristic"]),
    "living.obsidia_structural.correspond_v046": (["living_id", "obsidia_concept", "shared_structure", "limits", "persist"], ["correspondence_id", "epistemic_status", "is_proof"]),
    "living.analogy_boundary.enforce_v046": (["record_ids"], ["checked", "clean", "violations"]),
    "language.grammar_semantics.model_v046": (["phenomenon", "level", "rules", "exceptions", "persist"], ["record_id", "rebuilds_brody_linguistique"]),
    "language.ancient_scripts.acquire_v046": (["script_name", "region", "era", "encoding_principles", "deciphered", "source_id", "persist"], ["record_id", "script_name", "deciphered"]),
    "language.chinese_writing.analyze_v046": (["character_or_category", "liu_shu_class", "semantic_radical", "phonetic_component", "meaning", "persist"], ["record_id", "liu_shu_class"]),
    "symbol.context_concept.link_v046": (["symbol_id", "concept_id", "context_id", "meaning_note", "persist"], ["link_count", "epistemic_status"]),
    "symbol.representation.compare_v046": (["left_script", "right_script"], ["left_script", "right_script", "structural_axes"]),
    "cognition.classification_system.build_v046": (["system_name", "domain", "categories", "principles", "persist"], ["record_id", "category_count"]),
    "cognition.knowledge_transmission.trace_v046": (["medium", "era", "fidelity_mechanisms", "loss_risks", "persist"], ["trace_id", "medium"]),
    "language.meaning_structure.extract_v046": (["text_fragment", "context"], ["tokens", "contextual_markers"]),
    "symbol.visual_ideographic.describe_v046": (["symbol", "components", "composition_rule", "persist"], ["record_id", "component_count"]),
    "living.distributed_algorithm.abstract_v046": (["source_species", "rule_name", "parameters", "limits", "persist"], ["rule_id", "is_candidate_abstraction"]),
    "cognition.learning_path.catalog_v046": (["domain", "stages", "prerequisites", "persist"], ["path_id", "stage_count"]),
    "living_cognition.patrimony.capitalize_v046": (["record_ids", "title", "persist"], ["capitalized_id", "count"]),
    "living_cognition.consumer.export_v046": (["consumer", "record_ids"], ["consumer", "exported_count", "coupled"]),
}


def _run_lc46(op: str, ctx, p: dict):
    if op == "living.memory_subsystem.model_v046":
        rid = stable_identifier("uwg.v046.liv_mem", p.get("subsystem", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "living_memory_v046", "domain": "biological_memory", "subsystem": p.get("subsystem"), "mechanisms": p.get("mechanisms") or [], "substrates": p.get("substrates") or [], "conditions": p.get("conditions") or [], "limits": p.get("limits") or [], "source_id": p.get("source_id"), "analogy_is_proof": False, "created_at": utc_now()}, "phenomenon")
        return {"record_id": rid, "subsystem": p.get("subsystem"), "analogy_is_proof": False}

    if op == "living.plasticity_learning.model_v046":
        rid = stable_identifier("uwg.v046.plast", p.get("mechanism", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "plasticity_learning_v046", "domain": "biological_evolution", "mechanism": p.get("mechanism"), "timescale": p.get("timescale"), "conditions": p.get("conditions") or [], "limits": p.get("limits") or [], "created_at": utc_now()}, "phenomenon")
        return {"record_id": rid, "mechanism": p.get("mechanism")}

    if op == "living.navigation_perception.model_v046":
        rid = stable_identifier("uwg.v046.nav_perc", p.get("organism_or_group", ""), p.get("modality", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "navigation_perception_v046", "domain": "biological_evolution", "organism_or_group": p.get("organism_or_group"), "modality": p.get("modality"), "cues": p.get("cues") or [], "limits": p.get("limits") or [], "created_at": utc_now()}, "phenomenon")
        return {"record_id": rid, "modality": p.get("modality")}

    if op == "living.swarm_colony.model_v046":
        rid = stable_identifier("uwg.v046.swarm", p.get("taxon", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "swarm_colony_v046", "domain": "collective_intelligence", "taxon": p.get("taxon"), "local_rules": p.get("local_rules") or [], "emergent_behavior": p.get("emergent_behavior"), "feedbacks": p.get("feedbacks") or [], "limits": p.get("limits") or [], "bio_analogy_is_proof": False, "created_at": utc_now()}, "scientific_model")
        return {"record_id": rid, "taxon": p.get("taxon"), "bio_analogy_is_proof": False}

    if op == "living.emergence_stability.analyze_v046":
        pos = len(p.get("positive_feedbacks") or [])
        neg = len(p.get("negative_feedbacks") or [])
        res = len(p.get("resilience_factors") or [])
        return {"system_name": p.get("system_name"), "net_stabilizing": neg >= pos, "resilience_score_heuristic": round((neg + res) / max(1, pos + neg + res), 4)}

    if op == "living.obsidia_structural.correspond_v046":
        cid = stable_identifier("uwg.v046.liv_obs", p.get("living_id", ""), p.get("obsidia_concept", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "living_obsidia_correspondence_v046", "living_id": p.get("living_id"), "obsidia_concept": p.get("obsidia_concept"), "shared_structure": p.get("shared_structure") or [], "limits": p.get("limits") or [], "epistemic_status": "candidate_structural_correspondence", "is_proof": False, "created_at": utc_now()}, "knowledge_connection_candidate_v042")
        return {"correspondence_id": cid, "epistemic_status": "candidate_structural_correspondence", "is_proof": False}

    if op == "living.analogy_boundary.enforce_v046":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        viols = [i for i in ids if (ctx.store.get_node(i) or {}).get("bio_analogy_is_proof") is True or (ctx.store.get_node(i) or {}).get("is_proof") is True]
        return {"checked": len(ids), "clean": not viols, "violations": viols}

    if op == "language.grammar_semantics.model_v046":
        rid = stable_identifier("uwg.v046.lang_sem", p.get("phenomenon", ""), p.get("level", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "language_semantics_v046", "domain": "linguistics", "phenomenon": p.get("phenomenon"), "level": p.get("level"), "rules": p.get("rules") or [], "exceptions": p.get("exceptions") or [], "rebuilds_brody_linguistique": False, "created_at": utc_now()}, "concept")
        return {"record_id": rid, "rebuilds_brody_linguistique": False}

    if op == "language.ancient_scripts.acquire_v046":
        rid = stable_identifier("uwg.v046.anc_script", p.get("script_name", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "ancient_script_v046", "domain": "writing_systems", "script_name": p.get("script_name"), "region": p.get("region"), "era": p.get("era"), "encoding_principles": p.get("encoding_principles") or [], "deciphered": bool(p.get("deciphered", True)), "source_id": p.get("source_id"), "created_at": utc_now()}, "knowledge")
        return {"record_id": rid, "script_name": p.get("script_name"), "deciphered": bool(p.get("deciphered", True))}

    if op == "language.chinese_writing.analyze_v046":
        lclass = str(p.get("liu_shu_class") or "phono_semantic")
        rid = stable_identifier("uwg.v046.hanzi", p.get("character_or_category", ""), lclass)
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "chinese_writing_v046", "domain": "writing_systems", "character_or_category": p.get("character_or_category"), "liu_shu_class": lclass, "semantic_radical": p.get("semantic_radical"), "phonetic_component": p.get("phonetic_component"), "meaning": p.get("meaning"), "created_at": utc_now()}, "SymbolInterpretation")
        return {"record_id": rid, "liu_shu_class": lclass}

    if op == "symbol.context_concept.link_v046":
        sid, cid, ctx_id = str(p.get("symbol_id") or ""), str(p.get("concept_id") or ""), str(p.get("context_id") or "")
        cnt = 0
        if p.get("persist", True) and sid and cid:
            ctx.store.put_edge(RelationRecord(id=stable_identifier("uwg.v046.sym_con", sid, cid), subject_id=sid, object_id=cid, participants=[sid, cid], predicate="DENOTES_CONCEPT", epistemic_status="source_attributed", context={"meaning_note": p.get("meaning_note")}))
            cnt += 1
            if ctx_id:
                ctx.store.put_edge(RelationRecord(id=stable_identifier("uwg.v046.sym_ctx", sid, ctx_id), subject_id=sid, object_id=ctx_id, participants=[sid, ctx_id], predicate="IN_CONTEXT", epistemic_status="source_attributed"))
                cnt += 1
        return {"link_count": cnt, "epistemic_status": "source_attributed"}

    if op == "symbol.representation.compare_v046":
        return {"left_script": p.get("left_script"), "right_script": p.get("right_script"), "structural_axes": ["phonetic_granularity", "morphemic_coupling", "visual_compositionality", "semantic_determinatives"]}

    if op == "cognition.classification_system.build_v046":
        cats = list(p.get("categories") or [])
        rid = stable_identifier("uwg.v046.class_sys", p.get("system_name", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "classification_system_v046", "system_name": p.get("system_name"), "domain": p.get("domain"), "categories": cats, "principles": p.get("principles") or [], "created_at": utc_now()}, "knowledge")
        return {"record_id": rid, "category_count": len(cats)}

    if op == "cognition.knowledge_transmission.trace_v046":
        tid = stable_identifier("uwg.v046.trans", p.get("medium", ""), p.get("era", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": tid, "record_type": "knowledge_transmission_v046", "medium": p.get("medium"), "era": p.get("era"), "fidelity_mechanisms": p.get("fidelity_mechanisms") or [], "loss_risks": p.get("loss_risks") or [], "created_at": utc_now()}, "world_event")
        return {"trace_id": tid, "medium": p.get("medium")}

    if op == "language.meaning_structure.extract_v046":
        txt = str(p.get("text_fragment") or "")
        return {"tokens": [w for w in txt.split() if len(w) > 2], "contextual_markers": [p.get("context")] if p.get("context") else []}

    if op == "symbol.visual_ideographic.describe_v046":
        comps = list(p.get("components") or [])
        rid = stable_identifier("uwg.v046.vis_ideo", p.get("symbol", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "visual_ideographic_v046", "symbol": p.get("symbol"), "components": comps, "composition_rule": p.get("composition_rule"), "created_at": utc_now()}, "SymbolRecord")
        return {"record_id": rid, "component_count": len(comps)}

    if op == "living.distributed_algorithm.abstract_v046":
        rid = stable_identifier("uwg.v046.dist_alg", p.get("source_species", ""), p.get("rule_name", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "distributed_abstraction_v046", "source_species": p.get("source_species"), "rule_name": p.get("rule_name"), "parameters": p.get("parameters") or {}, "limits": p.get("limits") or [], "is_candidate_abstraction": True, "created_at": utc_now()}, "method")
        return {"rule_id": rid, "is_candidate_abstraction": True}

    if op == "cognition.learning_path.catalog_v046":
        stages = list(p.get("stages") or [])
        pid = stable_identifier("uwg.v046.learn_path", p.get("domain", ""), len(stages))
        if p.get("persist", True):
            ctx.store.put_node({"id": pid, "record_type": "learning_path_v046", "domain": p.get("domain"), "stages": stages, "prerequisites": p.get("prerequisites") or [], "created_at": utc_now()}, "path")
        return {"path_id": pid, "stage_count": len(stages)}

    if op == "living_cognition.patrimony.capitalize_v046":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        cid = stable_identifier("uwg.v046.lc_cap", p.get("title", ""), len(ids))
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "living_cognition_summary_v046", "title": p.get("title"), "record_ids": ids, "created_at": utc_now()}, "knowledge_summary")
        return {"capitalized_id": cid, "count": len(ids)}

    if op == "living_cognition.consumer.export_v046":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        return {"consumer": p.get("consumer") or "brody_linguistique", "exported_count": len(ids), "coupled": False}

    raise ValueError(f"No V0.46 living/cognition implementation for {op}")


def install_universal_construction_v046_living_cognition(engine, registry):
    """Register the 20 V0.46 living intelligence & language/symbolism capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in LC46_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.46 lc operation {key}")
        inputs, outputs = LC46_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.46 lc inputs must be an object")
            return _run_lc46(_op, ctx, payload)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.46", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
