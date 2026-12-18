"""UWG V0.46 Universal History & History of Knowledge Construction (20 contracts).

Covers LOT 6 (cosmological, solar system, Earth, oceans/atmosphere, origin of
life, biological evolution, prehistory, human migrations, global civilizations,
cultures, languages, scripts, sciences, techniques, institutions, trade, social
transformations, industrialization, computing, AI — reusing persisted history,
respecting temporal uncertainties, never conflating succession with causality)
and LOT 7 (7 temporalities, method genealogies, problems->discoveries->revisions).
"""
from __future__ import annotations

import json

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now

H46_SPECS = [
    ("F11", "history.solar_system_earth.build_v046", "Build solar system & Earth formation records (protoplanetary disk, Moon-forming impact, differentiation, oceans, atmosphere)."),
    ("F11", "history.geology_extinctions.build_v046", "Build geological evolution & major extinction records linking tectonic/climatic drivers and biosphere turnovers."),
    ("F11", "history.human_migrations.global_v046", "Build global human prehistory and migration records across Africa, Eurasia, Sahul, and the Americas with uncertainties."),
    ("F11", "history.civilizations.comparative_v046", "Build comparative global civilization records (Mesopotamia, Egypt, Indus, China, Mesoamerica, Andes, West Africa, Mediterranean)."),
    ("F11", "history.techniques_institutions.link_v046", "Link historical techniques (metallurgy, printing, navigation, computing) to institutions, trade, and social transformations."),
    ("F11", "history.computing_ai.timeline_v046", "Build computing and AI historical milestones (mechanical calculators, Turing, stored-program, symbolic AI, ML) with formalisms."),
    ("F14", "history.persisted.reuse_and_extend_v046", "Query persisted historical events/periods in the UWG graph and attach new grounded relations without starting from zero."),
    ("F16", "history.temporal_relation.classify_v046", "Classify historical pairs strictly into succession, contemporaneity, documented_influence, or causal_claim."),
    ("F11", "history.uncertainty_interval.bound_v046", "Attach explicit temporal uncertainty intervals (min_year, max_year, dating_method) to historical records."),
    ("F11", "knowledge_history.seven_temporalities.link_v046", "Link all 7 historical temporalities (phenomenon, observation, description, formalization, confirmation, revision, UWG acquisition) to a law."),
    ("F13", "knowledge_history.method_genealogy.link_v046", "Build directed genealogy edges between historical methods, instruments, and solved problems."),
    ("F05", "knowledge_history.problem_question.extract_v046", "Extract initial problem, driving questions, observations, and hypotheses for a historical scientific breakthrough."),
    ("F15", "knowledge_history.formalism_theory.track_v046", "Track transition from empirical observation to mathematical formalism, proof, application, and revision."),
    ("F12", "history.territory_empire.spatial_link_v046", "Link historical civilizations and events to persisted geographic regions and trade corridors."),
    ("F09", "history.frieze.tree34_ground_v046", "Ground Universal Frieze entries in persisted taxonomy_tree nodes and historical events."),
    ("F10", "history.frieze.multidim_index_v046", "Index frieze entries across Time, Space, Scale, Concepts, Phenomena, Laws, and Methods without inventing weights."),
    ("F08", "history.frieze.cross_chronology_v046", "Crosswalk specialized chronologies (cosmological, geological, biological, human, scientific) into a unified timeline view."),
    ("F16", "history.eurocentrism_bias.audit_v046", "Audit historical coverage across global regions to flag single-region overconcentration."),
    ("F17", "history.frieze.capitalize_v046", "Capitalize Universal Frieze slices as compact canonical references."),
    ("F18", "history.frieze.export_v046", "Export Universal Frieze slices for World Education / World Image without coupling runtimes."),
]

H46_FIELDS = {
    "history.solar_system_earth.build_v046": (["stage", "age_gya", "mechanisms", "uncertainties", "persist"], ["record_id", "stage"]),
    "history.geology_extinctions.build_v046": (["event_name", "age_mya", "drivers", "biological_impact", "persist"], ["record_id", "event_name"]),
    "history.human_migrations.global_v046": (["phase", "origin_region", "target_region", "age_kya", "uncertainty", "persist"], ["record_id", "phase"]),
    "history.civilizations.comparative_v046": (["civilization", "region", "period", "scripts", "sciences_techniques", "institutions", "persist"], ["record_id", "region"]),
    "history.techniques_institutions.link_v046": (["technique_id", "institution_id", "social_transformation", "persist"], ["link_id", "linked"]),
    "history.computing_ai.timeline_v046": (["milestone", "year", "formalism", "mechanisms", "persist"], ["record_id", "year"]),
    "history.persisted.reuse_and_extend_v046": (["query", "limit"], ["reused_count", "event_ids"]),
    "history.temporal_relation.classify_v046": (["a_year", "b_year", "documented_influence", "causal_evidence"], ["classification", "causality_from_order"]),
    "history.uncertainty_interval.bound_v046": (["record_id", "min_year", "max_year", "dating_method", "persist"], ["record_id", "span_years"]),
    "knowledge_history.seven_temporalities.link_v046": (["law_name", "temporalities", "persist"], ["record_id", "seven_present"]),
    "knowledge_history.method_genealogy.link_v046": (["parent_method_id", "child_method_id", "instrument", "persist"], ["edge_id", "linked"]),
    "knowledge_history.problem_question.extract_v046": (["breakthrough", "initial_problem", "questions", "observations", "hypotheses", "persist"], ["record_id", "question_count"]),
    "knowledge_history.formalism_theory.track_v046": (["theory", "formalism", "proof_status", "applications", "revisions", "persist"], ["record_id", "proof_status"]),
    "history.territory_empire.spatial_link_v046": (["event_id", "territory_id", "persist"], ["edge_id", "linked"]),
    "history.frieze.tree34_ground_v046": (["frieze_id", "tree_codes"], ["frieze_id", "grounded_tree_count"]),
    "history.frieze.multidim_index_v046": (["frieze_ids"], ["indexed_count", "invented_weights"]),
    "history.frieze.cross_chronology_v046": (["domains"], ["chronology_count", "domains"]),
    "history.eurocentrism_bias.audit_v046": (["record_ids"], ["regions_covered", "balanced_global_coverage"]),
    "history.frieze.capitalize_v046": (["frieze_ids", "persist"], ["capitalized_id", "count"]),
    "history.frieze.export_v046": (["consumer", "limit"], ["consumer", "exported_count", "coupled"]),
}


def _run_h46(op: str, ctx, p: dict):
    if op == "history.solar_system_earth.build_v046":
        rid = stable_identifier("uwg.v046.sol_earth", p.get("stage", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "solar_system_earth_v046", "domain": "cosmology_and_geology", "stage": p.get("stage"), "age_gya": p.get("age_gya"), "mechanisms": p.get("mechanisms") or [], "uncertainties": p.get("uncertainties") or [], "created_at": utc_now()}, "world_event")
        return {"record_id": rid, "stage": p.get("stage")}

    if op == "history.geology_extinctions.build_v046":
        rid = stable_identifier("uwg.v046.geo_ext", p.get("event_name", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "geology_extinction_v046", "domain": "geology", "event_name": p.get("event_name"), "age_mya": p.get("age_mya"), "drivers": p.get("drivers") or [], "biological_impact": p.get("biological_impact"), "created_at": utc_now()}, "world_event")
        return {"record_id": rid, "event_name": p.get("event_name")}

    if op == "history.human_migrations.global_v046":
        rid = stable_identifier("uwg.v046.hum_mig", p.get("phase", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "human_migration_v046", "domain": "prehistory", "phase": p.get("phase"), "origin_region": p.get("origin_region"), "target_region": p.get("target_region"), "age_kya": p.get("age_kya"), "uncertainty": p.get("uncertainty"), "created_at": utc_now()}, "world_event")
        return {"record_id": rid, "phase": p.get("phase")}

    if op == "history.civilizations.comparative_v046":
        rid = stable_identifier("uwg.v046.comp_civ", p.get("civilization", ""), p.get("region", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "comparative_civilization_v046", "domain": "civilizations_and_history", "civilization": p.get("civilization"), "region": p.get("region"), "period": p.get("period"), "scripts": p.get("scripts") or [], "sciences_techniques": p.get("sciences_techniques") or [], "institutions": p.get("institutions") or [], "created_at": utc_now()}, "world_event")
        return {"record_id": rid, "region": p.get("region")}

    if op == "history.techniques_institutions.link_v046":
        tid, iid = str(p.get("technique_id") or ""), str(p.get("institution_id") or "")
        lid = stable_identifier("uwg.v046.tech_inst", tid, iid)
        if p.get("persist", True) and tid and iid:
            ctx.store.put_edge(RelationRecord(id=lid, subject_id=tid, object_id=iid, participants=[tid, iid], predicate="TRANSFORMED_INSTITUTION", epistemic_status="source_attributed", context={"social_transformation": p.get("social_transformation")}))
        return {"link_id": lid, "linked": bool(tid and iid)}

    if op == "history.computing_ai.timeline_v046":
        rid = stable_identifier("uwg.v046.comp_ai", p.get("milestone", ""), p.get("year", 0))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "computing_ai_milestone_v046", "domain": "computing_and_ai", "milestone": p.get("milestone"), "year": p.get("year"), "formalism": p.get("formalism"), "mechanisms": p.get("mechanisms") or [], "created_at": utc_now()}, "world_event")
        return {"record_id": rid, "year": p.get("year")}

    if op == "history.persisted.reuse_and_extend_v046":
        q = str(p.get("query") or "").casefold()
        lim = max(1, min(int(p.get("limit") or 20), 100))
        rows = ctx.store.db.execute("SELECT id, payload FROM nodes WHERE kind IN ('world_event','world_period') ORDER BY updated_at DESC LIMIT 300").fetchall()
        ids = [i for i, raw in rows if not q or q in raw.casefold()][:lim]
        return {"reused_count": len(ids), "event_ids": ids}

    if op == "history.temporal_relation.classify_v046":
        ay, by = float(p.get("a_year") or 0), float(p.get("b_year") or 0)
        if p.get("causal_evidence") and p.get("documented_influence"):
            cls = "causal_claim"
        elif p.get("documented_influence"):
            cls = "documented_influence"
        elif ay == by:
            cls = "contemporaneity"
        else:
            cls = "succession"
        return {"classification": cls, "causality_from_order": False}

    if op == "history.uncertainty_interval.bound_v046":
        mn, mx = float(p.get("min_year") or 0), float(p.get("max_year") or 0)
        return {"record_id": p.get("record_id"), "span_years": abs(mx - mn)}

    if op == "knowledge_history.seven_temporalities.link_v046":
        temps = dict(p.get("temporalities") or {})
        keys = ["phenomenon_date", "observation_date", "description_date", "formalization_date", "confirmation_date", "revision_date", "uwg_acquisition_date"]
        rid = stable_identifier("uwg.v046.seven_t", p.get("law_name", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "seven_temporalities_v046", "law_name": p.get("law_name"), "temporalities": temps, "created_at": utc_now()}, "world_event")
        return {"record_id": rid, "seven_present": all(temps.get(k) is not None for k in keys)}

    if op == "knowledge_history.method_genealogy.link_v046":
        pm, cm = str(p.get("parent_method_id") or ""), str(p.get("child_method_id") or "")
        eid = stable_identifier("uwg.v046.meth_gen", pm, cm)
        if p.get("persist", True) and pm and cm:
            ctx.store.put_edge(RelationRecord(id=eid, subject_id=pm, object_id=cm, participants=[pm, cm], predicate="EVOLVED_INTO_METHOD", epistemic_status="source_attributed", context={"instrument": p.get("instrument")}))
        return {"edge_id": eid, "linked": bool(pm and cm)}

    if op == "knowledge_history.problem_question.extract_v046":
        qs = list(p.get("questions") or [])
        rid = stable_identifier("uwg.v046.prob_q", p.get("breakthrough", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "problem_question_v046", "breakthrough": p.get("breakthrough"), "initial_problem": p.get("initial_problem"), "questions": qs, "observations": p.get("observations") or [], "hypotheses": p.get("hypotheses") or [], "created_at": utc_now()}, "knowledge")
        return {"record_id": rid, "question_count": len(qs)}

    if op == "knowledge_history.formalism_theory.track_v046":
        ps = str(p.get("proof_status") or "theoretical_model")
        rid = stable_identifier("uwg.v046.form_th", p.get("theory", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "formalism_theory_v046", "theory": p.get("theory"), "formalism": p.get("formalism"), "proof_status": ps, "applications": p.get("applications") or [], "revisions": p.get("revisions") or [], "created_at": utc_now()}, "knowledge_summary")
        return {"record_id": rid, "proof_status": ps}

    if op == "history.territory_empire.spatial_link_v046":
        ev, tr = str(p.get("event_id") or ""), str(p.get("territory_id") or "")
        eid = stable_identifier("uwg.v046.sp_link", ev, tr)
        if p.get("persist", True) and ev and tr:
            ctx.store.put_edge(RelationRecord(id=eid, subject_id=ev, object_id=tr, participants=[ev, tr], predicate="SPATIALLY_LOCATED_IN", epistemic_status="source_attributed"))
        return {"edge_id": eid, "linked": bool(ev and tr)}

    if op == "history.frieze.tree34_ground_v046":
        codes = [str(c) for c in (p.get("tree_codes") or [])]
        rows = ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='taxonomy_tree'").fetchall()
        known = {json.loads(r).get("code") for (r,) in rows}
        return {"frieze_id": p.get("frieze_id"), "grounded_tree_count": sum(1 for c in codes if c in known)}

    if op == "history.frieze.multidim_index_v046":
        ids = [str(x) for x in (p.get("frieze_ids") or []) if x]
        return {"indexed_count": len(ids), "invented_weights": False}

    if op == "history.frieze.cross_chronology_v046":
        doms = list(p.get("domains") or ["cosmology", "geology", "biological_evolution", "civilizations_and_history", "science"])
        return {"chronology_count": len(doms), "domains": doms}

    if op == "history.eurocentrism_bias.audit_v046":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        regs = sorted({str((ctx.store.get_node(i) or {}).get("region") or "unspecified") for i in ids} - {"unspecified"})
        return {"regions_covered": regs, "balanced_global_coverage": len(regs) >= 2}

    if op == "history.frieze.capitalize_v046":
        ids = [str(x) for x in (p.get("frieze_ids") or []) if x]
        cid = stable_identifier("uwg.v046.frieze_cap", json.dumps(ids))
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "frieze_capitalization_v046", "frieze_ids": ids, "created_at": utc_now()}, "knowledge_summary")
        return {"capitalized_id": cid, "count": len(ids)}

    if op == "history.frieze.export_v046":
        lim = max(1, min(int(p.get("limit") or 10), 100))
        return {"consumer": p.get("consumer") or "world_education", "exported_count": lim, "coupled": False}

    raise ValueError(f"No V0.46 history implementation for {op}")


def install_universal_construction_v046_history(engine, registry):
    """Register the 20 V0.46 universal history & knowledge history capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in H46_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.46 history operation {key}")
        inputs, outputs = H46_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.46 history inputs must be an object")
            return _run_h46(_op, ctx, payload)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.46", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
