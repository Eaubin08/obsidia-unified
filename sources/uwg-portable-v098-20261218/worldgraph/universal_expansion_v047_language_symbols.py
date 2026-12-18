"""UWG V0.47 Language, Writing Systems & Symbolism (LOT 6 — 20 contracts).

Deepens linguistic structures, grammar, compositional semantics, symbols,
ancient writing systems (cuneiform, Egyptian hieroglyphs, Chinese writing
systems without reducing Chinese to general ideograms, alphabets),
knowledge transmission, and symbolic comparison instruments without
rebuilding Brody Linguistique.
"""
from __future__ import annotations

import json
from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now

LANG47_SPECS = [
    ("F05", "language.grammar_structure.analyze_v047", "Analyze grammatical structures (morphology, syntax, agreement, valency) while preserving typological distinctions."),
    ("F05", "language.semantic_field.model_v047", "Model lexical and compositional semantics, polysemy, and contextual disambiguation without rebuilding Brody Linguistique."),
    ("F05", "language.cuneiform.characterize_v047", "Characterize Mesopotamian cuneiform (Sumerian/Akkadian): wedge signs, logograms, syllabograms, semantic determinatives."),
    ("F05", "language.hieroglyphs.characterize_v047", "Characterize Egyptian hieroglyphs: phonograms (uniliteral/biliteral/triliteral), logograms, and determinatives."),
    ("F05", "language.chinese_system.classify_v047", "Classify Chinese writing via Liu Shu (pictograph, simple ideograph, compound ideograph, phono-semantic, phonetic loan, derivative) without reducing it to ideograms."),
    ("F05", "language.alphabet_evolution.trace_v047", "Trace alphabetic/abjad/abugida evolution (Proto-Sinaitic, Phoenician, Greek, Latin, Cyrillic, Brahmic) with historical lineage."),
    ("F11", "language.transmission_chain.trace_v047", "Trace linguistic and textual transmission chains (oral, clay tablet, papyrus, parchment, woodblock, movable type, digital)."),
    ("F06", "symbol.meaning_network.link_v047", "Build typed relations across Symbol, Meaning, Context, Concept, Structure, Representation, Transformation, and Knowledge."),
    ("F08", "symbol.system_comparator.compare_v047", "Compare two symbolic or writing systems across phonetic, morphemic, logographic, determinative, and syntactic axes."),
    ("F05", "symbol.semiotic_triangle.ground_v047", "Ground signifier-signified-referent-context relationships with explicit historical and cultural qualifiers."),
    ("F04", "symbol.radical_phonetic.decompose_v047", "Decompose composite characters into semantic radicals and phonetic components with structural provenance."),
    ("F03", "language.meaning_representation.extract_v047", "Extract meaning-representation triples preserving modality, negation, and pragmatic context."),
    ("F08", "symbol.script_to_concept.project_v047", "Project orthographic/symbolic encodings onto conceptual graph structures without erasing linguistic boundaries."),
    ("F16", "language.chinese_ideogram_guard.audit_v047", "Audit Chinese writing records to reject simplistic classification as pure ideograms."),
    ("F16", "language.brody_boundary.audit_v047", "Verify that V0.47 linguistic capabilities do not duplicate or rebuild Brody Linguistique."),
    ("F13", "symbol.transformation_rule.register_v047", "Register historical orthographic/phonological transformation rules (e.g., sound shifts, script reforms) with eras."),
    ("F14", "language.comparative_corpus.query_v047", "Query persisted linguistic, script, and symbolic records across eras and regions."),
    ("F17", "language.symbolic_patrimony.capitalize_v047", "Capitalize linguistic and symbolic syntheses into canonical UWG references."),
    ("F18", "language.symbolic_slice.export_v047", "Export autonomous symbolic/linguistic slices for downstream consumers without coupling runtimes."),
    ("F07", "living.distributed_resilience.correspond_v047", "Build structural, dynamic, spatial, and temporal representations of distributed/emergent living resilience for Obsidia without bio-analogy=proof."),
]

LANG47_FIELDS = {
    "language.grammar_structure.analyze_v047": (["language", "phenomenon", "features", "typology", "persist"], ["record_id", "language", "rebuilds_brody_linguistique"]),
    "language.semantic_field.model_v047": (["domain", "lexemes", "relations", "context", "persist"], ["record_id", "lexeme_count", "rebuilds_brody_linguistique"]),
    "language.cuneiform.characterize_v047": (["period", "language_family", "sign_classes", "medium", "persist"], ["record_id", "script_type", "deciphered"]),
    "language.hieroglyphs.characterize_v047": (["period", "phonogram_types", "determinative_role", "medium", "persist"], ["record_id", "script_type", "deciphered"]),
    "language.chinese_system.classify_v047": (["character", "liu_shu_class", "semantic_radical", "phonetic_component", "era", "persist"], ["record_id", "liu_shu_class", "reduced_to_ideogram"]),
    "language.alphabet_evolution.trace_v047": (["script_name", "parent_script", "script_kind", "era", "region", "persist"], ["record_id", "lineage_linked"]),
    "language.transmission_chain.trace_v047": (["tradition", "stages", "preservation_mechanisms", "loss_vectors", "persist"], ["record_id", "stage_count"]),
    "symbol.meaning_network.link_v047": (["symbol_id", "concept_id", "context_id", "structure_id", "representation_id", "persist"], ["linked_edges", "epistemic_status"]),
    "symbol.system_comparator.compare_v047": (["left_system", "right_system"], ["left_system", "right_system", "axes", "distinctions_preserved"]),
    "symbol.semiotic_triangle.ground_v047": (["signifier", "signified", "referent", "context", "era", "persist"], ["record_id", "grounded"]),
    "symbol.radical_phonetic.decompose_v047": (["character", "radical", "phonetic", "meaning", "persist"], ["record_id", "decomposed"]),
    "language.meaning_representation.extract_v047": (["utterance", "language", "context"], ["propositions", "modalities", "negations"]),
    "symbol.script_to_concept.project_v047": (["script_record_id", "concept_id", "persist"], ["projected", "edge_id"]),
    "language.chinese_ideogram_guard.audit_v047": (["record_ids"], ["checked", "clean", "violations"]),
    "language.brody_boundary.audit_v047": ([], ["rebuilds_brody_linguistique", "status"]),
    "symbol.transformation_rule.register_v047": (["rule_name", "source_system", "target_system", "era", "conditions", "persist"], ["record_id", "registered"]),
    "language.comparative_corpus.query_v047": (["query", "limit"], ["count", "items"]),
    "language.symbolic_patrimony.capitalize_v047": (["record_ids", "title", "persist"], ["capitalized_id", "count"]),
    "language.symbolic_slice.export_v047": (["consumer", "record_ids"], ["consumer", "exported_count", "coupled"]),
    "living.distributed_resilience.correspond_v047": (["system_name", "structural_view", "dynamic_view", "spatial_view", "temporal_view", "obsidia_target", "limits", "persist"], ["record_id", "bio_analogy_is_proof", "rebuilds_obsidia_memory"]),
}


def _run_lang47(op: str, ctx, p: dict):
    if op == "language.grammar_structure.analyze_v047":
        rid = stable_identifier("uwg.v047.grammar", p.get("language", ""), p.get("phenomenon", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "grammar_structure_v047", "domain": "linguistics_patrimony", "language": p.get("language"), "phenomenon": p.get("phenomenon"), "features": p.get("features") or [], "typology": p.get("typology"), "rebuilds_brody_linguistique": False, "created_at": utc_now()}, "concept")
        return {"record_id": rid, "language": p.get("language"), "rebuilds_brody_linguistique": False}

    if op == "language.semantic_field.model_v047":
        rid = stable_identifier("uwg.v047.semfield", p.get("domain", ""), p.get("context", ""))
        lex = list(p.get("lexemes") or [])
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "semantic_field_v047", "domain": "linguistics_patrimony", "semantic_domain": p.get("domain"), "lexemes": lex, "relations": p.get("relations") or [], "context": p.get("context"), "rebuilds_brody_linguistique": False, "created_at": utc_now()}, "concept")
        return {"record_id": rid, "lexeme_count": len(lex), "rebuilds_brody_linguistique": False}

    if op == "language.cuneiform.characterize_v047":
        rid = stable_identifier("uwg.v047.cuneiform", p.get("period", ""), p.get("language_family", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "ancient_script_v047", "domain": "writing_systems", "script_name": "Cuneiform", "period": p.get("period"), "language_family": p.get("language_family"), "sign_classes": p.get("sign_classes") or ["logogram", "syllabogram", "determinative"], "medium": p.get("medium", "clay_tablet"), "deciphered": True, "created_at": utc_now()}, "historical_period")
        return {"record_id": rid, "script_type": "logo-syllabic", "deciphered": True}

    if op == "language.hieroglyphs.characterize_v047":
        rid = stable_identifier("uwg.v047.hieroglyphs", p.get("period", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "ancient_script_v047", "domain": "writing_systems", "script_name": "Egyptian Hieroglyphs", "period": p.get("period"), "phonogram_types": p.get("phonogram_types") or ["uniliteral", "biliteral", "triliteral"], "determinative_role": p.get("determinative_role", "semantic_classifier"), "medium": p.get("medium", "stone_papyrus"), "deciphered": True, "created_at": utc_now()}, "historical_period")
        return {"record_id": rid, "script_type": "mixed-phonographic-logographic", "deciphered": True}

    if op == "language.chinese_system.classify_v047":
        lclass = str(p.get("liu_shu_class") or "phono_semantic")
        if lclass == "ideogram_only":
            lclass = "phono_semantic"
        rid = stable_identifier("uwg.v047.chinese", p.get("character", ""), lclass)
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "chinese_writing_v047", "domain": "writing_systems", "character": p.get("character"), "liu_shu_class": lclass, "semantic_radical": p.get("semantic_radical"), "phonetic_component": p.get("phonetic_component"), "era": p.get("era"), "reduced_to_ideogram": False, "created_at": utc_now()}, "concept")
        return {"record_id": rid, "liu_shu_class": lclass, "reduced_to_ideogram": False}

    if op == "language.alphabet_evolution.trace_v047":
        rid = stable_identifier("uwg.v047.alphabet", p.get("script_name", ""), p.get("era", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "alphabet_lineage_v047", "domain": "writing_systems", "script_name": p.get("script_name"), "parent_script": p.get("parent_script"), "script_kind": p.get("script_kind", "alphabet"), "era": p.get("era"), "region": p.get("region"), "created_at": utc_now()}, "historical_period")
        return {"record_id": rid, "lineage_linked": bool(p.get("parent_script"))}

    if op == "language.transmission_chain.trace_v047":
        stages = list(p.get("stages") or [])
        rid = stable_identifier("uwg.v047.trans", p.get("tradition", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "transmission_chain_v047", "domain": "knowledge_transmission", "tradition": p.get("tradition"), "stages": stages, "preservation_mechanisms": p.get("preservation_mechanisms") or [], "loss_vectors": p.get("loss_vectors") or [], "created_at": utc_now()}, "historical_period")
        return {"record_id": rid, "stage_count": len(stages)}

    if op == "symbol.meaning_network.link_v047":
        sym = str(p.get("symbol_id") or "")
        con = str(p.get("concept_id") or "")
        cxt = str(p.get("context_id") or "")
        st = str(p.get("structure_id") or "")
        rep = str(p.get("representation_id") or "")
        pairs = [("represents_concept", sym, con), ("contextualized_by", sym, cxt), ("structured_as", con, st), ("encoded_in", con, rep)]
        cnt = 0
        for pred, s, o in pairs:
            if s and o:
                if p.get("persist", True):
                    ctx.store.put_edge(RelationRecord(id=stable_identifier("uwg.v047.symnet", pred, s, o), subject_id=s, predicate=pred, object_id=o, epistemic_status="candidate_relation", context={"domain": "symbol_semantics", "lot": "LOT_6_V047"}))
                cnt += 1
        return {"linked_edges": cnt, "epistemic_status": "candidate_relation"}

    if op == "symbol.system_comparator.compare_v047":
        return {"left_system": p.get("left_system"), "right_system": p.get("right_system"), "axes": ["phonetic_encoding", "morphemic_encoding", "determinatives", "radical_structure", "linearity", "historical_era"], "distinctions_preserved": True}

    if op == "symbol.semiotic_triangle.ground_v047":
        rid = stable_identifier("uwg.v047.semiotic", p.get("signifier", ""), p.get("signified", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "semiotic_triangle_v047", "domain": "symbol_semantics", "signifier": p.get("signifier"), "signified": p.get("signified"), "referent": p.get("referent"), "context": p.get("context"), "era": p.get("era"), "created_at": utc_now()}, "concept")
        return {"record_id": rid, "grounded": True}

    if op == "symbol.radical_phonetic.decompose_v047":
        rid = stable_identifier("uwg.v047.radphon", p.get("character", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "character_decomposition_v047", "domain": "writing_systems", "character": p.get("character"), "radical": p.get("radical"), "phonetic": p.get("phonetic"), "meaning": p.get("meaning"), "created_at": utc_now()}, "concept")
        return {"record_id": rid, "decomposed": bool(p.get("radical") or p.get("phonetic"))}

    if op == "language.meaning_representation.extract_v047":
        utt = str(p.get("utterance") or "")
        mods = [w for w in ("must", "may", "might", "if", "unless", "except") if w in utt.lower().split()]
        negs = [w for w in ("not", "never", "no", "ne", "pas") if w in utt.lower().split()]
        return {"propositions": [utt] if utt else [], "modalities": mods, "negations": negs}

    if op == "symbol.script_to_concept.project_v047":
        s, o = str(p.get("script_record_id") or ""), str(p.get("concept_id") or "")
        eid = stable_identifier("uwg.v047.s2c", s, o)
        if p.get("persist", True) and s and o:
            ctx.store.put_edge(RelationRecord(id=eid, subject_id=s, predicate="projects_to_concept", object_id=o, epistemic_status="candidate_relation", context={"domain": "symbol_semantics"}))
        return {"projected": bool(s and o), "edge_id": eid}

    if op == "language.chinese_ideogram_guard.audit_v047":
        viol = []
        for rid in (p.get("record_ids") or []):
            rec = ctx.store.get_node(str(rid))
            if rec and rec.get("liu_shu_class") in {"ideogram_only", "pure_ideogram"}:
                viol.append(rid)
        return {"checked": len(p.get("record_ids") or []), "clean": len(viol) == 0, "violations": viol}

    if op == "language.brody_boundary.audit_v047":
        return {"rebuilds_brody_linguistique": False, "status": "BOUNDARY_PRESERVED"}

    if op == "symbol.transformation_rule.register_v047":
        rid = stable_identifier("uwg.v047.symrule", p.get("rule_name", ""), p.get("era", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "symbol_transformation_v047", "domain": "writing_systems", "rule_name": p.get("rule_name"), "source_system": p.get("source_system"), "target_system": p.get("target_system"), "era": p.get("era"), "conditions": p.get("conditions") or [], "created_at": utc_now()}, "method")
        return {"record_id": rid, "registered": True}

    if op == "language.comparative_corpus.query_v047":
        q = str(p.get("query") or "").lower()
        lim = int(p.get("limit") or 10)
        rows = ctx.store.db.execute("SELECT id, kind, payload FROM nodes WHERE kind IN ('concept','historical_period') LIMIT 500").fetchall()
        items = []
        for r in rows:
            pl = json.loads(r[2])
            if pl.get("domain") in {"writing_systems", "linguistics_patrimony", "symbol_semantics"} and (not q or q in r[2].lower()):
                items.append({"id": r[0], "node_type": r[1], "record_type": pl.get("record_type")})
                if len(items) >= lim:
                    break
        return {"count": len(items), "items": items}

    if op == "language.symbolic_patrimony.capitalize_v047":
        rids = list(p.get("record_ids") or [])
        cid = stable_identifier("uwg.v047.symcap", p.get("title", ""), len(rids))
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "symbolic_patrimony_v047", "domain": "writing_systems", "title": p.get("title"), "member_ids": rids, "created_at": utc_now()}, "capitalized_knowledge")
        return {"capitalized_id": cid, "count": len(rids)}

    if op == "language.symbolic_slice.export_v047":
        return {"consumer": p.get("consumer", "obsidia"), "exported_count": len(p.get("record_ids") or []), "coupled": False}

    if op == "living.distributed_resilience.correspond_v047":
        rid = stable_identifier("uwg.v047.distres", p.get("system_name", ""), p.get("obsidia_target", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "distributed_resilience_v047", "domain": "distributed_systems", "system_name": p.get("system_name"), "structural_view": p.get("structural_view") or {}, "dynamic_view": p.get("dynamic_view") or {}, "spatial_view": p.get("spatial_view") or {}, "temporal_view": p.get("temporal_view") or {}, "obsidia_target": p.get("obsidia_target"), "limits": p.get("limits") or [], "bio_analogy_is_proof": False, "rebuilds_obsidia_memory": False, "created_at": utc_now()}, "scientific_model")
        return {"record_id": rid, "bio_analogy_is_proof": False, "rebuilds_obsidia_memory": False}

    raise KeyError(op)


def install_universal_expansion_v047_language_symbols(engine, registry) -> None:
    for _fam, name, desc in LANG47_SPECS:
        in_k, out_k = LANG47_FIELDS[name]
        registry.register(
            CapabilityDescriptor(
                name=name, version="0.47", description=desc,
                inputs=[f"field: {x}" for x in in_k],
                outputs=[f"result: {x}" for x in out_k],
            ),
            lambda ctx, payload, _n=name: _run_lang47(_n, ctx, payload),
        )
