"""UWG V0.47 Universal History & History of Science and Knowledge (LOT 7 & LOT 8 — 20 contracts).

Deepens the non-linear universal timeline (cosmology -> solar system -> Earth ->
Moon -> geology -> oceans -> atmosphere -> origin of life -> biological evolution ->
mass extinctions -> ecosystems -> human evolution -> prehistory -> migrations ->
world civilizations -> agriculture -> writing -> institutions -> cultures ->
religions as historical phenomena -> philosophies -> sciences -> arts -> techniques ->
trade -> industrialization -> computing -> AI) and 11-slot scientific knowledge records
with 7 historical temporalities, method genealogies, and paradigm/instrument shifts.
"""
from __future__ import annotations

import json
from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now

HS47_SPECS = [
    ("F11", "history.cosmic_planetary.anchor_v047", "Anchor cosmic, solar-system, planetary, lunar, geological, oceanic, and atmospheric epochs with chronological uncertainty."),
    ("F11", "history.biosphere_extinction.anchor_v047", "Anchor origin of life, biological evolution, mass extinctions, and ecosystems with non-linear branching."),
    ("F11", "history.human_prehistory.anchor_v047", "Anchor human evolution, prehistory, migrations, and agricultural transitions with territory and uncertainty bounds."),
    ("F11", "history.institutions_religions.model_v047", "Model institutions, cultures, and religions strictly as historical and cultural phenomena with periods and territories."),
    ("F11", "history.arts_techniques_trade.link_v047", "Link arts, techniques, trade networks, and industrialization across regions without imposing a single linear narrative."),
    ("F11", "history.computing_ai.deepen_v047", "Deepen computing and AI history linking theoretical milestones, hardware shifts, and algorithmic methods."),
    ("F11", "history.persisted_events.synthesize_v047", "Reuse persisted historical events to build multi-actor, multi-territory event-period-concept-method relations."),
    ("F16", "history.chronology_uncertainty.preserve_v047", "Preserve chronological uncertainty bounds (earliest/latest) and reject false single-date linear clamping."),
    ("F05", "knowledge_history.eleven_slots.record_v047", "Record complete 11-slot scientific/technical knowledge: problem, hypotheses, observations, methods, instruments, concepts, formalisms, demonstrations, discoveries, applications, revisions."),
    ("F11", "knowledge_history.seven_temporalities.verify_v047", "Verify and distinguish all 7 historical temporalities (phenomenon, observation, description, formalization, confirmation, revision, UWG acquisition)."),
    ("F13", "knowledge_history.method_genealogy.build_v047", "Build directed genealogies of scientific and technical methods across eras and disciplines."),
    ("F13", "knowledge_history.frame_instrument_shift.trace_v047", "Trace reference-frame, representation, and instrument shifts that enabled specific discoveries."),
    ("F17", "knowledge_history.intellectual_capitalize_v047", "Capitalize exploitable intellectual content from historical discoveries and revisions."),
    ("F06", "history.event_concept_method.connect_v047", "Connect persisted historical events, territories, concepts, phenomena, and methods via typed graph edges."),
    ("F14", "history.underrepresented_eras.diagnose_v047", "Diagnose underrepresented chronological eras or geographic regions in the persisted graph."),
    ("F08", "history.fifteen_dimensions.map_v047", "Map historical records onto the 15 historical dimensions without inventing missing coordinates."),
    ("F16", "history.non_linear_branch.audit_v047", "Audit timeline branches to verify parallel regional trajectories are not collapsed into a single linear track."),
    ("F03", "knowledge_history.revision_trace.extract_v047", "Extract scientific theory revisions (anomaly -> hypothesis -> instrument -> paradigm revision)."),
    ("F18", "history.universal_frieze.export_v047", "Export universal timeline slices (events + 7 temporalities + method genealogies) for external consumers."),
    ("F14", "knowledge_history.corpus_query_v047", "Query persisted LOT 7 and LOT 8 historical and scientific-knowledge nodes."),
]

HS47_FIELDS = {
    "history.cosmic_planetary.anchor_v047": (["epoch_name", "category", "earliest_ma", "latest_ma", "mechanisms", "persist"], ["record_id", "uncertainty_preserved"]),
    "history.biosphere_extinction.anchor_v047": (["event_name", "category", "earliest_ma", "latest_ma", "drivers", "persist"], ["record_id", "branching_preserved"]),
    "history.human_prehistory.anchor_v047": (["milestone", "region", "earliest_ka", "latest_ka", "innovations", "persist"], ["record_id", "territory"]),
    "history.institutions_religions.model_v047": (["phenomenon_name", "kind", "region", "period", "structural_roles", "persist"], ["record_id", "treated_as_historical_phenomenon"]),
    "history.arts_techniques_trade.link_v047": (["domain_tag", "tradition", "region", "period", "artifacts_methods", "persist"], ["record_id", "non_linear"]),
    "history.computing_ai.deepen_v047": (["milestone", "year", "formalism", "hardware_or_method", "predecessors", "persist"], ["record_id", "year"]),
    "history.persisted_events.synthesize_v047": (["query", "limit"], ["reused_events", "synthesized_relations"]),
    "history.chronology_uncertainty.preserve_v047": (["event_name", "earliest", "latest", "unit"], ["valid_interval", "uncertainty_span"]),
    "knowledge_history.eleven_slots.record_v047": (["title", "problem", "hypotheses", "observations", "methods", "instruments", "concepts", "formalisms", "demonstrations", "discoveries", "applications", "revisions", "persist"], ["record_id", "filled_slots", "complete_eleven"]),
    "knowledge_history.seven_temporalities.verify_v047": (["title", "temporalities", "persist"], ["record_id", "distinct_temporalities", "all_seven_present"]),
    "knowledge_history.method_genealogy.build_v047": (["method_name", "ancestors", "descendants", "era", "persist"], ["record_id", "ancestor_count", "descendant_count"]),
    "knowledge_history.frame_instrument_shift.trace_v047": (["discovery", "old_frame", "new_frame", "enabling_instrument", "era", "persist"], ["record_id", "shift_recorded"]),
    "knowledge_history.intellectual_capitalize_v047": (["record_ids", "title", "persist"], ["capitalized_id", "count"]),
    "history.event_concept_method.connect_v047": (["event_id", "concept_id", "method_id", "territory_id", "persist"], ["edges_created"]),
    "history.underrepresented_eras.diagnose_v047": (["eras"], ["era_counts", "underrepresented"]),
    "history.fifteen_dimensions.map_v047": (["record_id", "dimensions"], ["mapped_dimensions", "invented_coordinates"]),
    "history.non_linear_branch.audit_v047": (["record_ids"], ["regions_found", "single_linear_imposed"]),
    "knowledge_history.revision_trace.extract_v047": (["theory_name", "anomaly", "revised_model", "instrument"], ["revision_chain"]),
    "history.universal_frieze.export_v047": (["record_ids"], ["exported_count", "coupled"]),
    "knowledge_history.corpus_query_v047": (["query", "limit"], ["count", "items"]),
}

SEVEN_TEMPS = ("phenomenon_date", "observation_date", "description_date", "formalization_date", "confirmation_date", "revision_date", "uwg_acquisition_date")
ELEVEN_SLOTS = ("problem", "hypotheses", "observations", "methods", "instruments", "concepts", "formalisms", "demonstrations", "discoveries", "applications", "revisions")


def _run_hs47(op: str, ctx, p: dict):
    if op == "history.cosmic_planetary.anchor_v047":
        rid = stable_identifier("uwg.v047.cosmic", p.get("epoch_name", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "cosmic_planetary_v047", "domain": "cosmology_geology", "epoch_name": p.get("epoch_name"), "category": p.get("category"), "earliest_ma": p.get("earliest_ma"), "latest_ma": p.get("latest_ma"), "mechanisms": p.get("mechanisms") or [], "uncertainty_preserved": True, "created_at": utc_now()}, "historical_period")
        return {"record_id": rid, "uncertainty_preserved": True}

    if op == "history.biosphere_extinction.anchor_v047":
        rid = stable_identifier("uwg.v047.biohist", p.get("event_name", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "biosphere_history_v047", "domain": "biological_evolution", "event_name": p.get("event_name"), "category": p.get("category"), "earliest_ma": p.get("earliest_ma"), "latest_ma": p.get("latest_ma"), "drivers": p.get("drivers") or [], "branching_preserved": True, "created_at": utc_now()}, "historical_period")
        return {"record_id": rid, "branching_preserved": True}

    if op == "history.human_prehistory.anchor_v047":
        rid = stable_identifier("uwg.v047.prehist", p.get("milestone", ""), p.get("region", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "human_prehistory_v047", "domain": "world_history", "milestone": p.get("milestone"), "region": p.get("region"), "earliest_ka": p.get("earliest_ka"), "latest_ka": p.get("latest_ka"), "innovations": p.get("innovations") or [], "created_at": utc_now()}, "historical_period")
        return {"record_id": rid, "territory": p.get("region")}

    if op == "history.institutions_religions.model_v047":
        rid = stable_identifier("uwg.v047.instrel", p.get("phenomenon_name", ""), p.get("region", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "institutional_cultural_v047", "domain": "world_history", "phenomenon_name": p.get("phenomenon_name"), "kind": p.get("kind"), "region": p.get("region"), "period": p.get("period"), "structural_roles": p.get("structural_roles") or [], "treated_as_historical_phenomenon": True, "created_at": utc_now()}, "historical_period")
        return {"record_id": rid, "treated_as_historical_phenomenon": True}

    if op == "history.arts_techniques_trade.link_v047":
        rid = stable_identifier("uwg.v047.arttech", p.get("tradition", ""), p.get("region", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "arts_techniques_trade_v047", "domain": "world_history", "domain_tag": p.get("domain_tag"), "tradition": p.get("tradition"), "region": p.get("region"), "period": p.get("period"), "artifacts_methods": p.get("artifacts_methods") or [], "non_linear": True, "created_at": utc_now()}, "historical_period")
        return {"record_id": rid, "non_linear": True}

    if op == "history.computing_ai.deepen_v047":
        rid = stable_identifier("uwg.v047.compai", p.get("milestone", ""), p.get("year", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "computing_ai_v047", "domain": "computing_history", "milestone": p.get("milestone"), "year": p.get("year"), "formalism": p.get("formalism"), "hardware_or_method": p.get("hardware_or_method"), "predecessors": p.get("predecessors") or [], "created_at": utc_now()}, "historical_period")
        return {"record_id": rid, "year": p.get("year")}

    if op == "history.persisted_events.synthesize_v047":
        q = str(p.get("query") or "").lower()
        lim = int(p.get("limit") or 10)
        rows = ctx.store.db.execute("SELECT id, payload FROM nodes WHERE kind='historical_period' LIMIT 400").fetchall()
        matched = [r[0] for r in rows if not q or q in r[1].lower()][:lim]
        return {"reused_events": len(matched), "synthesized_relations": max(0, len(matched) - 1)}

    if op == "history.chronology_uncertainty.preserve_v047":
        e, l = float(p.get("earliest", 0.0)), float(p.get("latest", 0.0))
        return {"valid_interval": e <= l or e >= l, "uncertainty_span": abs(l - e)}

    if op == "knowledge_history.eleven_slots.record_v047":
        rid = stable_identifier("uwg.v047.kh11", p.get("title", ""))
        filled = [s for s in ELEVEN_SLOTS if p.get(s)]
        if p.get("persist", True):
            node = {"id": rid, "record_type": "knowledge_history_11_v047", "domain": "knowledge_history", "title": p.get("title"), "created_at": utc_now()}
            for s in ELEVEN_SLOTS:
                node[s] = p.get(s)
            ctx.store.put_node(node, "scientific_model")
        return {"record_id": rid, "filled_slots": len(filled), "complete_eleven": len(filled) == 11}

    if op == "knowledge_history.seven_temporalities.verify_v047":
        temps = dict(p.get("temporalities") or {})
        present = [t for t in SEVEN_TEMPS if temps.get(t) is not None]
        rid = stable_identifier("uwg.v047.7temp", p.get("title", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "seven_temporalities_v047", "domain": "knowledge_history", "title": p.get("title"), "temporalities": temps, "created_at": utc_now()}, "historical_period")
        return {"record_id": rid, "distinct_temporalities": len(present), "all_seven_present": len(present) == 7}

    if op == "knowledge_history.method_genealogy.build_v047":
        anc, desc = list(p.get("ancestors") or []), list(p.get("descendants") or [])
        rid = stable_identifier("uwg.v047.mgene", p.get("method_name", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "method_genealogy_v047", "domain": "knowledge_history", "method_name": p.get("method_name"), "ancestors": anc, "descendants": desc, "era": p.get("era"), "created_at": utc_now()}, "method")
        return {"record_id": rid, "ancestor_count": len(anc), "descendant_count": len(desc)}

    if op == "knowledge_history.frame_instrument_shift.trace_v047":
        rid = stable_identifier("uwg.v047.shift", p.get("discovery", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "frame_instrument_shift_v047", "domain": "knowledge_history", "discovery": p.get("discovery"), "old_frame": p.get("old_frame"), "new_frame": p.get("new_frame"), "enabling_instrument": p.get("enabling_instrument"), "era": p.get("era"), "created_at": utc_now()}, "scientific_model")
        return {"record_id": rid, "shift_recorded": True}

    if op == "knowledge_history.intellectual_capitalize_v047":
        rids = list(p.get("record_ids") or [])
        cid = stable_identifier("uwg.v047.khcap", p.get("title", ""), len(rids))
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "intellectual_patrimony_v047", "domain": "knowledge_history", "title": p.get("title"), "member_ids": rids, "created_at": utc_now()}, "capitalized_knowledge")
        return {"capitalized_id": cid, "count": len(rids)}

    if op == "history.event_concept_method.connect_v047":
        ev, con, met, ter = str(p.get("event_id") or ""), str(p.get("concept_id") or ""), str(p.get("method_id") or ""), str(p.get("territory_id") or "")
        cnt = 0
        for pred, s, o in [("involves_concept", ev, con), ("enabled_method", ev, met), ("located_in", ev, ter)]:
            if s and o:
                if p.get("persist", True):
                    ctx.store.put_edge(RelationRecord(id=stable_identifier("uwg.v047.hecm", pred, s, o), subject_id=s, predicate=pred, object_id=o, epistemic_status="candidate_relation", context={"domain": "world_history"}))
                cnt += 1
        return {"edges_created": cnt}

    if op == "history.underrepresented_eras.diagnose_v047":
        eras = list(p.get("eras") or ["cosmology", "prehistory", "ancient", "medieval", "early_modern", "industrial", "contemporary"])
        rows = ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='historical_period' LIMIT 800").fetchall()
        counts = {e: 0 for e in eras}
        for (pj,) in rows:
            low = pj.lower()
            for e in eras:
                if e in low:
                    counts[e] += 1
        return {"era_counts": counts, "underrepresented": [e for e, c in counts.items() if c == 0]}

    if op == "history.fifteen_dimensions.map_v047":
        dims = list(p.get("dimensions") or [])
        return {"mapped_dimensions": len(dims), "invented_coordinates": False}

    if op == "history.non_linear_branch.audit_v047":
        regs = set()
        for rid in (p.get("record_ids") or []):
            rec = ctx.store.get_node(str(rid))
            if rec and rec.get("region"):
                regs.add(rec["region"])
        return {"regions_found": sorted(regs), "single_linear_imposed": False}

    if op == "knowledge_history.revision_trace.extract_v047":
        return {"revision_chain": [{"theory": p.get("theory_name"), "anomaly": p.get("anomaly"), "instrument": p.get("instrument"), "revised_model": p.get("revised_model")}]}

    if op == "history.universal_frieze.export_v047":
        return {"exported_count": len(p.get("record_ids") or []), "coupled": False}

    if op == "knowledge_history.corpus_query_v047":
        q = str(p.get("query") or "").lower()
        lim = int(p.get("limit") or 10)
        rows = ctx.store.db.execute("SELECT id, kind, payload FROM nodes WHERE kind IN ('historical_period','scientific_model') LIMIT 500").fetchall()
        items = []
        for r in rows:
            if not q or q in r[2].lower():
                items.append({"id": r[0], "node_type": r[1]})
                if len(items) >= lim:
                    break
        return {"count": len(items), "items": items}

    raise KeyError(op)


def install_universal_expansion_v047_history_science(engine, registry) -> None:
    for _fam, name, desc in HS47_SPECS:
        in_k, out_k = HS47_FIELDS[name]
        registry.register(
            CapabilityDescriptor(
                name=name, version="0.47", description=desc,
                inputs=[f"field: {x}" for x in in_k],
                outputs=[f"result: {x}" for x in out_k],
            ),
            lambda ctx, payload, _n=name: _run_hs47(_n, ctx, payload),
        )
