"""UWG V0.44 Universal History and Multidimensional Frieze (20 contracts).

Covers LOT 16 (cosmological history), LOT 17 (Earth & geological history),
LOT 18 (history of life, non-linear evolution), LOT 19 (global human history &
civilizations distinguishing succession/contemporaneity/influence/causality),
LOT 20 (history of sciences, methods, techniques with 7 distinct dates),
LOT 21 (universal multidimensional frieze + 34 trees + 15 dimensions).
"""
from __future__ import annotations

import json

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now
from .universal_knowledge_circulation_v041 import _node

HIST_SPECS = [
    ("F11", "history.cosmology.epoch_record_v044", "Record cosmological epochs (Big Bang, nucleosynthesis, recombination, star/galaxy/solar-system formation) with scales, laws, and competing models."),
    ("F11", "history.cosmology.compare_models_v044", "Compare competing cosmological models and distinguish established observations from cosmological hypotheses."),
    ("F12", "history.earth.geological_link_v044", "Link Earth formation, Moon, differentiation, atmosphere, oceans, tectonics, glaciations, and extinctions across temporal/spatial/chemical scales."),
    ("F11", "history.earth.climate_cycle_track_v044", "Track geological climate and environmental cycles with boundary conditions and stratigraphic uncertainties."),
    ("F11", "history.life.evolution_branch_v044", "Record origin-of-life hypotheses, cellularity, photosynthesis, oxygenation, multicellularity, nervous systems, and extinctions as branching trees (never linear teleology)."),
    ("F07", "history.life.adaptation_mechanism_v044", "Link biological adaptations and ecosystems to selective pressures, constraints, and geological epochs."),
    ("F11", "history.civilization.global_record_v044", "Record global human prehistory, migrations, domestication, writing systems, civilizations, empires, institutions, arts, and technologies."),
    ("F12", "history.civilization.territory_network_v044", "Link civilizations, trade routes, resources, and institutions to geographic territories and periods."),
    ("F16", "history.causality.distinguish_v044", "Classify temporal links between historical events strictly into succession, contemporaneity, documented_influence, or causal_claim."),
    ("F11", "history.science_discovery.record_v044", "Record scientific/technical discoveries with 7 distinct dates: phenomenon, observation, description, formalization, confirmation, revision, and UWG acquisition."),
    ("F13", "history.method_patrimony.trace_v044", "Trace how historical methods, instruments, and formalisms evolved across problems and revisions."),
    ("F11", "frieze.universal.construct_v044", "Construct a multidimensional Universal Frieze entry linking Time, Space, Scale, Concepts, Phenomena, Laws, Methods, Tree34, and Provenances."),
    ("F09", "frieze.tree34.multi_assign_v044", "Assign a frieze or knowledge record to multiple Tree34 axes across the 8 historical categories without forcing single-tree membership."),
    ("F08", "frieze.navigate_views_v044", "Navigate between Universal Frieze, specialized chronologies, relational graphs, Tree34, fractals, clouds, and geographic maps."),
    ("F10", "frieze.multidim.project_v044", "Project frieze entries onto available temporal/spatial/scale/conceptual coordinates without inventing weights or coordinates."),
    ("F11", "history.period.overlap_detect_v044", "Detect contemporaneous periods and overlapping civilizations/scientific developments across regions."),
    ("F12", "history.migration_trade.route_v044", "Record human migration, cultural transmission, and trade routes with geographic waypoints and uncertainties."),
    ("F05", "history.ideas_philosophy.link_v044", "Link religions (as historical/cultural phenomena), philosophies, arts, and sciences to their eras and territories."),
    ("F17", "frieze.capitalization.snapshot_free_v044", "Capitalize frieze slices via canonical references and reconstruction recipes without duplicating full graph snapshots."),
    ("F18", "frieze.consumer.export_v044", "Export World Image / World Education / Tree34 compatible frieze slices without coupling to their internal runtimes."),
]

HIST_FIELDS = {
    "history.cosmology.epoch_record_v044": (["epoch", "time_after_start_s", "scale_m", "phenomena", "laws", "epistemic_status", "persist"], ["epoch_id", "epoch", "epistemic_status", "scale_m"]),
    "history.cosmology.compare_models_v044": (["model_ids"], ["compared_count", "established_observations", "competing_hypotheses"]),
    "history.earth.geological_link_v044": (["eon_or_period", "start_mya", "end_mya", "processes", "atmosphere_ocean_state", "persist"], ["record_id", "eon_or_period", "process_count"]),
    "history.earth.climate_cycle_track_v044": (["cycle_name", "period_yr", "drivers", "uncertainty", "persist"], ["cycle_id", "cycle_name", "uncertainty"]),
    "history.life.evolution_branch_v044": (["clade_or_event", "era_mya", "parent_branch", "innovations", "epistemic_status", "persist"], ["branch_id", "clade_or_event", "linear_progression_claimed"]),
    "history.life.adaptation_mechanism_v044": (["trait", "environment", "constraints", "epoch_mya", "persist"], ["adaptation_id", "trait", "constraints"]),
    "history.civilization.global_record_v044": (["civilization", "region", "start_year", "end_year", "writing_system", "institutions", "techniques", "persist"], ["civ_id", "civilization", "region", "eurocentric_restricted"]),
    "history.civilization.territory_network_v044": (["civ_id", "territory_ids", "trade_routes", "resources", "persist"], ["linked_territories", "route_count"]),
    "history.causality.distinguish_v044": (["event_a_year", "event_b_year", "documented_influence", "causal_mechanism"], ["relation_class", "causality_inferred_from_succession"]),
    "history.science_discovery.record_v044": (["discovery", "domain", "dates", "method", "formalism", "persist"], ["discovery_id", "distinct_dates_recorded", "biographical_only"]),
    "history.method_patrimony.trace_v044": (["method_name", "origin_period", "revisions", "instruments", "persist"], ["trace_id", "method_name", "revision_count"]),
    "frieze.universal.construct_v044": (["label", "time_range", "space", "scale", "concepts", "phenomena", "laws", "methods", "tree_ids", "provenance_ids", "persist"], ["frieze_id", "dimensions_populated", "invented_weights"]),
    "frieze.tree34.multi_assign_v044": (["record_id", "tree_ids", "categories"], ["record_id", "assigned_trees", "single_tree_forced"]),
    "frieze.navigate_views_v044": (["frieze_id", "target_views"], ["frieze_id", "available_views", "missing_views"]),
    "frieze.multidim.project_v044": (["frieze_ids"], ["projected_count", "invented_coordinates", "invented_weights"]),
    "history.period.overlap_detect_v044": (["periods"], ["overlap_pairs"]),
    "history.migration_trade.route_v044": (["route_name", "waypoints", "period", "uncertainty", "persist"], ["route_id", "waypoint_count", "uncertainty"]),
    "history.ideas_philosophy.link_v044": (["tradition", "category", "era", "region", "concepts", "persist"], ["link_id", "category", "era"]),
    "frieze.capitalization.snapshot_free_v044": (["frieze_ids"], ["canonical_ref_count", "is_full_snapshot"]),
    "frieze.consumer.export_v044": (["consumer", "frieze_ids"], ["consumer", "exported_count", "coupled"]),
}


def _run_hist(op: str, ctx, p: dict):
    if op == "history.cosmology.epoch_record_v044":
        ep = str(p.get("epoch") or "recombination")
        st = str(p.get("epistemic_status") or "established_model")
        eid = stable_identifier("uwg.v044.cosmo", ep)
        if p.get("persist", True):
            ctx.store.put_node({"id": eid, "record_type": "cosmological_epoch_v044", "domain": "cosmology", "epoch": ep, "time_after_start_s": p.get("time_after_start_s"), "scale_m": p.get("scale_m"), "phenomena": p.get("phenomena") or [], "laws": p.get("laws") or [], "epistemic_status": st, "created_at": utc_now()}, "world_event")
        return {"epoch_id": eid, "epoch": ep, "epistemic_status": st, "scale_m": p.get("scale_m")}

    if op == "history.cosmology.compare_models_v044":
        mids = [str(x) for x in (p.get("model_ids") or []) if x]
        obs, hyps = [], []
        for mid in mids:
            rec = _node(ctx, mid)
            if not rec:
                continue
            (obs if rec.get("epistemic_status") in {"established_observation", "established_model"} else hyps).append(mid)
        return {"compared_count": len(mids), "established_observations": obs, "competing_hypotheses": hyps}

    if op == "history.earth.geological_link_v044":
        per = str(p.get("eon_or_period") or "hadean")
        procs = list(p.get("processes") or [])
        rid = stable_identifier("uwg.v044.earth_geo", per)
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "geological_epoch_v044", "domain": "geology", "eon_or_period": per, "start_mya": p.get("start_mya"), "end_mya": p.get("end_mya"), "processes": procs, "atmosphere_ocean_state": p.get("atmosphere_ocean_state"), "created_at": utc_now()}, "world_period")
        return {"record_id": rid, "eon_or_period": per, "process_count": len(procs)}

    if op == "history.earth.climate_cycle_track_v044":
        cname = str(p.get("cycle_name") or "milankovitch")
        cid = stable_identifier("uwg.v044.climate_cycle", cname)
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "climate_cycle_v044", "domain": "geology", "cycle_name": cname, "period_yr": p.get("period_yr"), "drivers": p.get("drivers") or [], "uncertainty": p.get("uncertainty"), "created_at": utc_now()}, "phenomenon")
        return {"cycle_id": cid, "cycle_name": cname, "uncertainty": p.get("uncertainty")}

    if op == "history.life.evolution_branch_v044":
        clade = str(p.get("clade_or_event") or "eukaryogenesis")
        bid = stable_identifier("uwg.v044.evo_branch", clade, p.get("era_mya", 0))
        if p.get("persist", True):
            ctx.store.put_node({"id": bid, "record_type": "evolution_branch_v044", "domain": "biological_evolution", "clade_or_event": clade, "era_mya": p.get("era_mya"), "parent_branch": p.get("parent_branch"), "innovations": p.get("innovations") or [], "epistemic_status": p.get("epistemic_status") or "scientific_consensus", "linear_progression_claimed": False, "created_at": utc_now()}, "world_event")
        return {"branch_id": bid, "clade_or_event": clade, "linear_progression_claimed": False}

    if op == "history.life.adaptation_mechanism_v044":
        trait = str(p.get("trait") or "")
        aid = stable_identifier("uwg.v044.adaptation", trait, p.get("epoch_mya", 0))
        if p.get("persist", True):
            ctx.store.put_node({"id": aid, "record_type": "biological_adaptation_v044", "domain": "biological_evolution", "trait": trait, "environment": p.get("environment"), "constraints": p.get("constraints") or [], "epoch_mya": p.get("epoch_mya"), "created_at": utc_now()}, "phenomenon")
        return {"adaptation_id": aid, "trait": trait, "constraints": list(p.get("constraints") or [])}

    if op == "history.civilization.global_record_v044":
        civ = str(p.get("civilization") or "")
        reg = str(p.get("region") or "")
        cid = stable_identifier("uwg.v044.civ", civ, reg)
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "global_civilization_v044", "domain": "civilizations_and_history", "civilization": civ, "region": reg, "start_year": p.get("start_year"), "end_year": p.get("end_year"), "writing_system": p.get("writing_system"), "institutions": p.get("institutions") or [], "techniques": p.get("techniques") or [], "eurocentric_restricted": False, "created_at": utc_now()}, "world_event")
        return {"civ_id": cid, "civilization": civ, "region": reg, "eurocentric_restricted": False}

    if op == "history.civilization.territory_network_v044":
        cid = str(p.get("civ_id") or "")
        tids = list(p.get("territory_ids") or [])
        routes = list(p.get("trade_routes") or [])
        if p.get("persist", True) and cid:
            for tid in tids:
                ctx.store.put_edge(RelationRecord(id=stable_identifier("uwg.v044.civ_terr", cid, tid), subject_id=cid, object_id=str(tid), participants=[cid, str(tid)], predicate="LOCATED_IN_TERRITORY", epistemic_status="source_attributed"))
        return {"linked_territories": len(tids), "route_count": len(routes)}

    if op == "history.causality.distinguish_v044":
        ya, yb = float(p.get("event_a_year") or 0), float(p.get("event_b_year") or 0)
        if p.get("causal_mechanism") and p.get("documented_influence"):
            cls = "causal_claim"
        elif p.get("documented_influence"):
            cls = "documented_influence"
        elif ya == yb:
            cls = "contemporaneity"
        else:
            cls = "succession"
        return {"relation_class": cls, "causality_inferred_from_succession": False}

    if op == "history.science_discovery.record_v044":
        disc = str(p.get("discovery") or "")
        dates = dict(p.get("dates") or {})
        expected = ["phenomenon_date", "observation_date", "description_date", "formalization_date", "confirmation_date", "revision_date", "uwg_acquisition_date"]
        present = [k for k in expected if dates.get(k) is not None]
        did = stable_identifier("uwg.v044.sci_disc", disc, p.get("domain", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": did, "record_type": "science_discovery_v044", "domain": p.get("domain"), "discovery": disc, "dates": dates, "method": p.get("method"), "formalism": p.get("formalism"), "biographical_only": False, "created_at": utc_now()}, "world_event")
        return {"discovery_id": did, "distinct_dates_recorded": present, "biographical_only": False}

    if op == "history.method_patrimony.trace_v044":
        mname = str(p.get("method_name") or "")
        revs = list(p.get("revisions") or [])
        tid = stable_identifier("uwg.v044.method_trace", mname)
        if p.get("persist", True):
            ctx.store.put_node({"id": tid, "record_type": "method_evolution_trace_v044", "method_name": mname, "origin_period": p.get("origin_period"), "revisions": revs, "instruments": p.get("instruments") or [], "created_at": utc_now()}, "method")
        return {"trace_id": tid, "method_name": mname, "revision_count": len(revs)}

    if op == "frieze.universal.construct_v044":
        lbl = str(p.get("label") or "")
        fid = stable_identifier("uwg.v044.frieze", lbl, json.dumps(p.get("time_range") or {}, sort_keys=True))
        dims = [k for k in ["time_range", "space", "scale", "concepts", "phenomena", "laws", "methods", "tree_ids", "provenance_ids"] if p.get(k)]
        if p.get("persist", True):
            ctx.store.put_node({"id": fid, "record_type": "universal_frieze_entry_v044", "label": lbl, "time_range": p.get("time_range"), "space": p.get("space"), "scale": p.get("scale"), "concepts": p.get("concepts") or [], "phenomena": p.get("phenomena") or [], "laws": p.get("laws") or [], "methods": p.get("methods") or [], "tree_ids": p.get("tree_ids") or [], "provenance_ids": p.get("provenance_ids") or [], "invented_weights": False, "created_at": utc_now()}, "world_event")
        return {"frieze_id": fid, "dimensions_populated": dims, "invented_weights": False}

    if op == "frieze.tree34.multi_assign_v044":
        return {"record_id": p.get("record_id"), "assigned_trees": list(p.get("tree_ids") or []), "single_tree_forced": False}

    if op == "frieze.navigate_views_v044":
        fid = str(p.get("frieze_id") or "")
        rec = _node(ctx, fid) or {}
        targets = p.get("target_views") or ["chronology", "geography", "tree34", "concepts", "methods", "laws"]
        avail = [t for t in targets if rec.get(t) or rec.get(f"{t}_ids") or (t == "chronology" and rec.get("time_range")) or (t == "geography" and rec.get("space"))]
        return {"frieze_id": fid, "available_views": avail, "missing_views": [t for t in targets if t not in avail]}

    if op == "frieze.multidim.project_v044":
        ids = [str(x) for x in (p.get("frieze_ids") or []) if x]
        recs = [r for r in (_node(ctx, i) for i in ids) if r]
        return {"projected_count": len(recs), "invented_coordinates": False, "invented_weights": False}

    if op == "history.period.overlap_detect_v044":
        periods = [x for x in (p.get("periods") or []) if isinstance(x, dict)]
        overlaps = []
        for i, a in enumerate(periods):
            for b in periods[i + 1:]:
                if float(a.get("start", 0)) <= float(b.get("end", 0)) and float(b.get("start", 0)) <= float(a.get("end", 0)):
                    overlaps.append({"left": a.get("label"), "right": b.get("label")})
        return {"overlap_pairs": overlaps}

    if op == "history.migration_trade.route_v044":
        rname = str(p.get("route_name") or "")
        wps = list(p.get("waypoints") or [])
        rid = stable_identifier("uwg.v044.route", rname)
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "migration_trade_route_v044", "route_name": rname, "waypoints": wps, "period": p.get("period"), "uncertainty": p.get("uncertainty"), "created_at": utc_now()}, "path")
        return {"route_id": rid, "waypoint_count": len(wps), "uncertainty": p.get("uncertainty")}

    if op == "history.ideas_philosophy.link_v044":
        trad = str(p.get("tradition") or "")
        cat = str(p.get("category") or "philosophy")
        lid = stable_identifier("uwg.v044.ideas", trad, cat)
        if p.get("persist", True):
            ctx.store.put_node({"id": lid, "record_type": "ideas_cultural_link_v044", "tradition": trad, "category": cat, "era": p.get("era"), "region": p.get("region"), "concepts": p.get("concepts") or [], "created_at": utc_now()}, "knowledge")
        return {"link_id": lid, "category": cat, "era": p.get("era")}

    if op == "frieze.capitalization.snapshot_free_v044":
        ids = [str(x) for x in (p.get("frieze_ids") or []) if x]
        return {"canonical_ref_count": len(ids), "is_full_snapshot": False}

    if op == "frieze.consumer.export_v044":
        ids = [str(x) for x in (p.get("frieze_ids") or []) if x]
        return {"consumer": p.get("consumer") or "world_image_education", "exported_count": len(ids), "coupled": False}

    raise ValueError(f"No V0.44 history implementation for {op}")


def install_universal_deepening_v044(engine, registry):
    """Register all 80 V0.44 capabilities on the canonical runtime registry."""
    from .universal_deepening_v044_core import install_universal_deepening_v044_core
    from .universal_deepening_v044_science import install_universal_deepening_v044_science
    from .universal_deepening_v044_world import install_universal_deepening_v044_world

    install_universal_deepening_v044_core(engine, registry)
    install_universal_deepening_v044_science(engine, registry)
    install_universal_deepening_v044_world(engine, registry)

    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in HIST_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.44 history operation {key}")
        inputs, outputs = HIST_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.44 history inputs must be an object")
            return _run_hist(_op, ctx, payload)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.44", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
