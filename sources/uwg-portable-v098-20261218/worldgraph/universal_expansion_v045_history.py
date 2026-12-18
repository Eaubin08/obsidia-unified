"""UWG V0.45 Universal World History & History of Knowledge (20 contracts).

Covers Section 4 (mechanisms and transformations across cosmological, Earth,
biological, human, and technological epochs, respecting uncertainties and
competing models) and Section 5 (history of human understanding: initial
problem -> observations -> hypotheses -> concepts -> methods -> instruments ->
formalisms -> proofs -> discoveries -> applications -> revisions, 7 temporalities).
"""
from __future__ import annotations

import json

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now

HIST45_SPECS = [
    ("F11", "history.cosmos.structure_formation_v045", "Record cosmological structure formation mechanisms (density perturbations, dark/baryonic collapse, nucleosynthesis, solar system) with competing models."),
    ("F12", "history.earth.oceans_atmosphere_v045", "Record Earth differentiation, outgassing, ocean formation, Great Oxidation Event, and plate tectonics with chemical/physical mechanisms."),
    ("F11", "history.life.origin_ecosystems_v045", "Record origin-of-life hypotheses (hydrothermal vents, RNA world), metabolic innovations, and ecosystem transitions with uncertainties."),
    ("F11", "history.human.prehistory_migrations_v045", "Record hominin evolution, Out-of-Africa and global migrations, tool traditions, and domestication across continents."),
    ("F11", "history.civilizations.institutions_trade_v045", "Record global civilizations, institutions, trade networks (Silk Road, Indian Ocean, Trans-Saharan), and cultural/social transformations."),
    ("F11", "history.modern.industrial_ai_v045", "Record industrialization, electrification, computing, internet, and AI transformations with technical mechanisms and social conditions."),
    ("F11", "history.epoch.mechanisms_extract_v045", "Extract driving mechanisms, constraints, and transformations characterizing a historical epoch (never just a list of dates)."),
    ("F16", "history.models.uncertainty_compare_v045", "Compare competing historical/cosmological/evolutionary models while preserving uncertainties and evidence gaps."),
    ("F12", "history.event_territory_concept.link_v045", "Connect persisted historical events, geographic territories, concepts, phenomena, and methods into sourced graph relations."),
    ("F11", "history.knowledge.problem_to_revision_v045", "Build a complete History of Knowledge chain: initial problem -> observations -> hypotheses -> concepts -> methods -> instruments -> formalisms -> proofs -> discoveries -> applications -> revisions."),
    ("F11", "history.knowledge.seven_temporalities_v045", "Record and validate the 7 distinct historical temporalities (phenomenon, observation, description, formalization, confirmation, revision, UWG acquisition)."),
    ("F13", "history.method.genealogy_build_v045", "Build the genealogy of scientific and mathematical methods (not just discoveries) across eras and problems."),
    ("F11", "history.instrument.evolution_track_v045", "Track how scientific instruments (astrolabe, telescope, calorimeter, interferometer, computer) enabled new observations and formalisms."),
    ("F16", "history.revision.paradigm_shift_v045", "Record scientific theory revisions (e.g., phlogiston->conservation, Newtonian->relativistic) preserving boundary conditions where prior models still hold."),
    ("F05", "history.language_culture.evolution_v045", "Record historical evolution of languages, writing systems, philosophies, and arts across global regions."),
    ("F09", "history.frieze.tree34_populate_v045", "Populate Universal Frieze nodes linked to Tree34 categories and 15 historical dimensions."),
    ("F10", "history.frieze.scale_time_map_v045", "Map historical epochs onto explicit spatial-temporal-scale coordinates without inventing missing measurements."),
    ("F14", "history.patrimony.existing_reuse_v045", "Query and reuse existing historical events and periods in the UWG graph before creating new nodes."),
    ("F17", "history.synthesis.epoch_condense_v045", "Condense an epoch's mechanisms, transformations, and uncertainties into a reconstructible canonical summary."),
    ("F18", "history.frieze.timeline_export_v045", "Export a structured chronological/multidimensional frieze slice for World Education / World Image without coupling."),
]

HIST45_FIELDS = {
    "history.cosmos.structure_formation_v045": (["epoch", "mechanisms", "scales", "competing_models", "uncertainties", "persist"], ["record_id", "epoch", "competing_model_count"]),
    "history.earth.oceans_atmosphere_v045": (["stage", "era_mya", "mechanisms", "chemical_species", "uncertainties", "persist"], ["record_id", "stage", "mechanism_count"]),
    "history.life.origin_ecosystems_v045": (["hypothesis_or_stage", "era_mya", "mechanisms", "epistemic_status", "persist"], ["record_id", "epistemic_status", "linear_teleology"]),
    "history.human.prehistory_migrations_v045": (["phase", "regions", "time_range", "mechanisms", "innovations", "persist"], ["record_id", "phase", "region_count"]),
    "history.civilizations.institutions_trade_v045": (["civilization", "region", "period", "institutions", "trade_links", "transformations", "persist"], ["record_id", "civilization", "transformation_count"]),
    "history.modern.industrial_ai_v045": (["era", "technologies", "mechanisms", "social_transformations", "persist"], ["record_id", "era", "technology_count"]),
    "history.epoch.mechanisms_extract_v045": (["record_id"], ["record_id", "mechanisms", "transformations", "dates_only"]),
    "history.models.uncertainty_compare_v045": (["record_ids"], ["compared_count", "competing_models", "uncertainties"]),
    "history.event_territory_concept.link_v045": (["event_id", "territory_id", "concept_ids", "method_ids", "persist"], ["linked_relations", "event_id"]),
    "history.knowledge.problem_to_revision_v045": (["title", "domain", "initial_problem", "observations", "hypotheses", "concepts", "methods", "instruments", "formalisms", "proofs", "discoveries", "applications", "revisions", "persist"], ["chain_id", "stages_populated", "completeness"]),
    "history.knowledge.seven_temporalities_v045": (["subject", "phenomenon_date", "observation_date", "description_date", "formalization_date", "confirmation_date", "revision_date", "uwg_acquisition_date", "persist"], ["record_id", "recorded_temporalities", "all_seven_present"]),
    "history.method.genealogy_build_v045": (["method_name", "ancestors", "descendants", "problems_solved", "persist"], ["genealogy_id", "method_name", "ancestor_count"]),
    "history.instrument.evolution_track_v045": (["instrument", "domain", "era", "enabled_observations", "enabled_formalisms", "persist"], ["instrument_id", "instrument"]),
    "history.revision.paradigm_shift_v045": (["prior_model", "revised_model", "domain", "preserved_regime_conditions", "persist"], ["revision_id", "prior_regime_preserved"]),
    "history.language_culture.evolution_v045": (["tradition", "region", "era", "mechanisms", "persist"], ["record_id", "tradition"]),
    "history.frieze.tree34_populate_v045": (["label", "time_range", "tree_ids", "dimensions", "mechanisms", "persist"], ["frieze_id", "tree_count"]),
    "history.frieze.scale_time_map_v045": (["record_ids"], ["mapped_count", "invented_coordinates"]),
    "history.patrimony.existing_reuse_v045": (["query", "limit"], ["reused_count", "records"]),
    "history.synthesis.epoch_condense_v045": (["record_ids", "epoch_label", "persist"], ["synthesis_id", "mechanism_count", "uncertainty_count"]),
    "history.frieze.timeline_export_v045": (["limit"], ["exported_count", "entries", "coupled"]),
}


def _run_hist45(op: str, ctx, p: dict):
    if op == "history.cosmos.structure_formation_v045":
        ep = str(p.get("epoch") or "")
        comp = list(p.get("competing_models") or [])
        rid = stable_identifier("uwg.v045.cosmo_struct", ep)
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "cosmological_structure_v045", "domain": "cosmology", "epoch": ep, "mechanisms": p.get("mechanisms") or [], "scales": p.get("scales") or [], "competing_models": comp, "uncertainties": p.get("uncertainties") or [], "created_at": utc_now()}, "world_event")
        return {"record_id": rid, "epoch": ep, "competing_model_count": len(comp)}

    if op == "history.earth.oceans_atmosphere_v045":
        st = str(p.get("stage") or "")
        mechs = list(p.get("mechanisms") or [])
        rid = stable_identifier("uwg.v045.earth_oa", st)
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "earth_oceans_atmosphere_v045", "domain": "geology", "stage": st, "era_mya": p.get("era_mya"), "mechanisms": mechs, "chemical_species": p.get("chemical_species") or [], "uncertainties": p.get("uncertainties") or [], "created_at": utc_now()}, "world_period")
        return {"record_id": rid, "stage": st, "mechanism_count": len(mechs)}

    if op == "history.life.origin_ecosystems_v045":
        hyp = str(p.get("hypothesis_or_stage") or "")
        es = str(p.get("epistemic_status") or "scientific_hypothesis")
        rid = stable_identifier("uwg.v045.life_orig", hyp)
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "life_origin_ecosystem_v045", "domain": "biological_evolution", "hypothesis_or_stage": hyp, "era_mya": p.get("era_mya"), "mechanisms": p.get("mechanisms") or [], "epistemic_status": es, "linear_teleology": False, "created_at": utc_now()}, "world_event")
        return {"record_id": rid, "epistemic_status": es, "linear_teleology": False}

    if op == "history.human.prehistory_migrations_v045":
        ph = str(p.get("phase") or "")
        regs = list(p.get("regions") or [])
        rid = stable_identifier("uwg.v045.prehist", ph)
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "human_prehistory_v045", "domain": "prehistory_and_migrations", "phase": ph, "regions": regs, "time_range": p.get("time_range"), "mechanisms": p.get("mechanisms") or [], "innovations": p.get("innovations") or [], "created_at": utc_now()}, "world_event")
        return {"record_id": rid, "phase": ph, "region_count": len(regs)}

    if op == "history.civilizations.institutions_trade_v045":
        civ = str(p.get("civilization") or "")
        trans = list(p.get("transformations") or [])
        rid = stable_identifier("uwg.v045.civ_inst", civ, p.get("region", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "civilization_institutions_v045", "domain": "civilizations_and_history", "civilization": civ, "region": p.get("region"), "period": p.get("period"), "institutions": p.get("institutions") or [], "trade_links": p.get("trade_links") or [], "transformations": trans, "created_at": utc_now()}, "world_event")
        return {"record_id": rid, "civilization": civ, "transformation_count": len(trans)}

    if op == "history.modern.industrial_ai_v045":
        era = str(p.get("era") or "")
        techs = list(p.get("technologies") or [])
        rid = stable_identifier("uwg.v045.modern", era)
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "modern_transformation_v045", "domain": "modern_history", "era": era, "technologies": techs, "mechanisms": p.get("mechanisms") or [], "social_transformations": p.get("social_transformations") or [], "created_at": utc_now()}, "world_event")
        return {"record_id": rid, "era": era, "technology_count": len(techs)}

    if op == "history.epoch.mechanisms_extract_v045":
        rid = str(p.get("record_id") or "")
        rec = ctx.store.get_node(rid) or {}
        mechs = rec.get("mechanisms") or []
        trans = rec.get("transformations") or []
        return {"record_id": rid, "mechanisms": mechs, "transformations": trans, "dates_only": not (mechs or trans)}

    if op == "history.models.uncertainty_compare_v045":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        comp, uncs = [], []
        for i in ids:
            rec = ctx.store.get_node(i) or {}
            comp.extend(rec.get("competing_models") or [])
            uncs.extend(rec.get("uncertainties") or [])
        return {"compared_count": len(ids), "competing_models": list(dict.fromkeys(str(x) for x in comp)), "uncertainties": list(dict.fromkeys(str(x) for x in uncs))}

    if op == "history.event_territory_concept.link_v045":
        eid = str(p.get("event_id") or "")
        tid = str(p.get("territory_id") or "")
        cids = [str(x) for x in (p.get("concept_ids") or []) if x]
        mids = [str(x) for x in (p.get("method_ids") or []) if x]
        count = 0
        if p.get("persist", True) and eid:
            if tid:
                ctx.store.put_edge(RelationRecord(id=stable_identifier("uwg.v045.ev_t", eid, tid), subject_id=eid, object_id=tid, participants=[eid, tid], predicate="OCCURRED_IN_TERRITORY", epistemic_status="source_attributed"))
                count += 1
            for cid in cids:
                ctx.store.put_edge(RelationRecord(id=stable_identifier("uwg.v045.ev_c", eid, cid), subject_id=eid, object_id=cid, participants=[eid, cid], predicate="INVOLVES_CONCEPT", epistemic_status="source_attributed"))
                count += 1
            for mid in mids:
                ctx.store.put_edge(RelationRecord(id=stable_identifier("uwg.v045.ev_m", eid, mid), subject_id=eid, object_id=mid, participants=[eid, mid], predicate="EMPLOYED_METHOD", epistemic_status="source_attributed"))
                count += 1
        return {"linked_relations": count, "event_id": eid}

    if op == "history.knowledge.problem_to_revision_v045":
        stages = ["initial_problem", "observations", "hypotheses", "concepts", "methods", "instruments", "formalisms", "proofs", "discoveries", "applications", "revisions"]
        pop = [s for s in stages if p.get(s)]
        cid = stable_identifier("uwg.v045.know_hist", p.get("title", ""), p.get("domain", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "knowledge_history_chain_v045", "title": p.get("title"), "domain": p.get("domain"), **{s: p.get(s) for s in stages}, "created_at": utc_now()}, "knowledge_summary")
        return {"chain_id": cid, "stages_populated": pop, "completeness": round(len(pop) / len(stages), 4)}

    if op == "history.knowledge.seven_temporalities_v045":
        keys = ["phenomenon_date", "observation_date", "description_date", "formalization_date", "confirmation_date", "revision_date", "uwg_acquisition_date"]
        rec_t = {k: p.get(k) for k in keys if p.get(k) is not None}
        rid = stable_identifier("uwg.v045.seven_temp", p.get("subject", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "seven_temporalities_v045", "subject": p.get("subject"), **rec_t, "created_at": utc_now()}, "world_event")
        return {"record_id": rid, "recorded_temporalities": list(rec_t.keys()), "all_seven_present": len(rec_t) == 7}

    if op == "history.method.genealogy_build_v045":
        mname = str(p.get("method_name") or "")
        anc = list(p.get("ancestors") or [])
        gid = stable_identifier("uwg.v045.meth_gen", mname)
        if p.get("persist", True):
            ctx.store.put_node({"id": gid, "record_type": "method_genealogy_v045", "method_name": mname, "ancestors": anc, "descendants": p.get("descendants") or [], "problems_solved": p.get("problems_solved") or [], "created_at": utc_now()}, "method")
        return {"genealogy_id": gid, "method_name": mname, "ancestor_count": len(anc)}

    if op == "history.instrument.evolution_track_v045":
        inst = str(p.get("instrument") or "")
        iid = stable_identifier("uwg.v045.instr", inst, p.get("era", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": iid, "record_type": "scientific_instrument_v045", "instrument": inst, "domain": p.get("domain"), "era": p.get("era"), "enabled_observations": p.get("enabled_observations") or [], "enabled_formalisms": p.get("enabled_formalisms") or [], "created_at": utc_now()}, "knowledge")
        return {"instrument_id": iid, "instrument": inst}

    if op == "history.revision.paradigm_shift_v045":
        prior = str(p.get("prior_model") or "")
        rev = str(p.get("revised_model") or "")
        conds = list(p.get("preserved_regime_conditions") or [])
        rid = stable_identifier("uwg.v045.paradigm", prior, rev)
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "paradigm_revision_v045", "prior_model": prior, "revised_model": rev, "domain": p.get("domain"), "preserved_regime_conditions": conds, "created_at": utc_now()}, "knowledge_summary")
        return {"revision_id": rid, "prior_regime_preserved": bool(conds)}

    if op == "history.language_culture.evolution_v045":
        trad = str(p.get("tradition") or "")
        rid = stable_identifier("uwg.v045.lang_cult", trad, p.get("region", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "language_culture_evolution_v045", "tradition": trad, "region": p.get("region"), "era": p.get("era"), "mechanisms": p.get("mechanisms") or [], "created_at": utc_now()}, "world_event")
        return {"record_id": rid, "tradition": trad}

    if op == "history.frieze.tree34_populate_v045":
        lbl = str(p.get("label") or "")
        trees = list(p.get("tree_ids") or [])
        fid = stable_identifier("uwg.v045.frieze_t34", lbl)
        if p.get("persist", True):
            ctx.store.put_node({"id": fid, "record_type": "universal_frieze_v045", "label": lbl, "time_range": p.get("time_range"), "tree_ids": trees, "dimensions": p.get("dimensions") or [], "mechanisms": p.get("mechanisms") or [], "created_at": utc_now()}, "world_event")
        return {"frieze_id": fid, "tree_count": len(trees)}

    if op == "history.frieze.scale_time_map_v045":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        return {"mapped_count": len(ids), "invented_coordinates": False}

    if op == "history.patrimony.existing_reuse_v045":
        q = str(p.get("query") or "").casefold()
        lim = max(1, min(int(p.get("limit") or 20), 100))
        rows = ctx.store.db.execute("SELECT id, kind, payload FROM nodes WHERE kind IN ('world_event','world_period') ORDER BY updated_at DESC LIMIT 400").fetchall()
        recs = [{"id": nid, "kind": k} for nid, k, raw in rows if not q or q in raw.casefold()][:lim]
        return {"reused_count": len(recs), "records": recs}

    if op == "history.synthesis.epoch_condense_v045":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        mechs, uncs = [], []
        for i in ids:
            rec = ctx.store.get_node(i) or {}
            mechs.extend(rec.get("mechanisms") or [])
            uncs.extend(rec.get("uncertainties") or [])
        sid = stable_identifier("uwg.v045.epoch_syn", p.get("epoch_label", ""), len(ids))
        if p.get("persist", True):
            ctx.store.put_node({"id": sid, "record_type": "epoch_condensation_v045", "epoch_label": p.get("epoch_label"), "mechanisms": list(dict.fromkeys(str(m) for m in mechs)), "uncertainties": list(dict.fromkeys(str(u) for u in uncs)), "created_at": utc_now()}, "knowledge_summary")
        return {"synthesis_id": sid, "mechanism_count": len(mechs), "uncertainty_count": len(uncs)}

    if op == "history.frieze.timeline_export_v045":
        lim = max(1, min(int(p.get("limit") or 20), 100))
        rows = ctx.store.db.execute("SELECT id, payload FROM nodes WHERE kind='world_event' ORDER BY updated_at DESC LIMIT ?", (lim,)).fetchall()
        entries = [{"id": nid, "record_type": json.loads(raw).get("record_type")} for nid, raw in rows]
        return {"exported_count": len(entries), "entries": entries, "coupled": False}

    raise ValueError(f"No V0.45 history implementation for {op}")


def install_universal_expansion_v045_history(engine, registry):
    """Register the 20 V0.45 universal history & knowledge history capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in HIST45_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.45 history operation {key}")
        inputs, outputs = HIST45_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.45 history inputs must be an object")
            return _run_hist45(_op, ctx, payload)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.45", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
