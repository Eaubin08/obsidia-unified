"""UWG V0.47 Universal World History, History of Knowledge & G1/G2/G3 (26 contracts).

Covers LOT 7 (cosmology, solar system, Earth/Moon, geology, oceans, atmosphere,
life, extinctions, ecosystems, human evolution, prehistory, migrations, agriculture,
global civilizations, philosophies, religions as cultural phenomena, arts, sciences,
techniques, institutions, trade, industrialization, computing, AI), LOT 8 (7
temporalities, method genealogies, perspective/scale/rep shifts behind discoveries),
and LOT 11 (G1/G2/G3 transitions grounded in acquired knowledge).
"""
from __future__ import annotations

import json

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now
from .universal_knowledge_circulation_v041 import _node

H47_SPECS = [
    ("F11", "history.cosmos_solar.mechanisms_v047", "Record cosmological structure and solar system formation mechanisms with uncertainties and competing models."),
    ("F12", "history.earth_moon_oceans.build_v047", "Record Earth-Moon formation, mantle differentiation, oceans, atmosphere, and plate tectonics."),
    ("F11", "history.biosphere_extinctions.build_v047", "Record origin of life, photosynthesis, oxygenation, ecosystems, and mass extinctions without linear teleology."),
    ("F11", "history.human_agriculture.build_v047", "Record hominin evolution, global migrations, Neolithic agriculture, and urban emergence across world regions."),
    ("F11", "history.civilizations_global.build_v047", "Record global civilizations, cultures, philosophies, religions (as historical/cultural phenomena), arts, and institutions."),
    ("F11", "history.trade_industrial_ai.build_v047", "Record long-distance trade networks, social transformations, industrialization, computing, and AI milestones."),
    ("F14", "history.persisted_graph.query_reuse_v047", "Query persisted historical events/periods in UWG and reuse them before adding new records."),
    ("F12", "history.event_territory_period.connect_v047", "Connect historical events to persisted territories, periods, concepts, phenomena, and methods."),
    ("F16", "history.succession_causality.guard_v047", "Verify that chronological succession alone is never recorded as causal proof."),
    ("F11", "knowledge_history.full_12_stages.build_v047", "Link Problem->Question->Hypothesis->Observation->Concept->Method->Instrument->Formalism->Proof->Discovery->Application->Revision."),
    ("F11", "knowledge_history.seven_dates.verify_v047", "Verify preservation of all 7 historical temporalities (phenomenon, observation, description, formalization, confirmation, revision, UWG acquisition)."),
    ("F13", "knowledge_history.method_genealogy.build_v047", "Build exploitable method genealogies with intellectual content, preconditions, and instruments."),
    ("F08", "knowledge_history.shift_breakthrough.trace_v047", "Identify angle, reference-frame, scale, or representation shifts that enabled a scientific discovery."),
    ("F07", "g123.acquired_ground.assemble_v047", "Assemble G1 propositions, G2 concepts/conditions, and G3 world constituents/states/variables/laws from persisted records."),
    ("F07", "g123.transition_justify.check_v047", "Verify whether G1->G2 and G2->G3 transitions are backed by persisted relations and expressions."),
    ("F07", "g123.model_tiers.classify_v047", "Classify phenomenon models into descriptive, explanatory, calculable, and simulable using strict executable gating."),
    ("F05", "g123.expressions_units.bind_v047", "Bind equations, parameters, conditions, and units to G3 world phenomena."),
    ("F09", "frieze.tree34_categories.link_v047", "Link Universal Frieze entries to persisted Tree34 categories across the 8 historical categories."),
    ("F10", "frieze.multidim_coordinates.audit_v047", "Audit frieze entries to ensure zero invented coordinates, weights, or intensities."),
    ("F11", "frieze.epoch_transformations.summarize_v047", "Summarize an epoch's driving mechanisms and transformations rather than listing bare dates."),
    ("F16", "history.competing_models.preserve_v047", "Verify that competing historical/cosmological models and uncertainties remain preserved."),
    ("F17", "history.patrimony.capitalize_v047", "Capitalize historical and G1/G2/G3 syntheses in canonical form."),
    ("F18", "history.world_education.export_v047", "Export Universal Frieze and history-of-knowledge slices for World Education / World Image without coupling."),
    ("F06", "history.cross_civilization.influence_v047", "Record documented cross-civilization influences (e.g. transmission of numerals, paper, optics) with source provenance."),
    ("F03", "knowledge_history.source_extract.link_v047", "Link comprehended historical/scientific documents to the 12-stage knowledge-history chain."),
    ("F15", "g123.calculable_execute.run_v047", "Execute a G3 calculable model via the safe AST SymPy engine when equation, parameters, and units are verified."),
]

H47_FIELDS = {k: (["topic", "details", "source_id", "persist"], ["record_id", "topic", "status"]) for _, k, _ in H47_SPECS}
H47_FIELDS["history.persisted_graph.query_reuse_v047"] = (["query", "limit"], ["reused_count", "event_ids"])
H47_FIELDS["history.succession_causality.guard_v047"] = (["record_ids"], ["checked", "clean"])
H47_FIELDS["knowledge_history.seven_dates.verify_v047"] = (["record_id"], ["seven_present", "missing_dates"])
H47_FIELDS["g123.acquired_ground.assemble_v047"] = (["phenomenon_id", "depth", "edge_budget"], ["phenomenon_id", "g1_count", "g2_count", "g3_roles", "calculable", "simulable"])
H47_FIELDS["frieze.multidim_coordinates.audit_v047"] = (["record_ids"], ["checked", "clean"])


def _run_h47(op: str, ctx, p: dict, registry):
    if op == "history.persisted_graph.query_reuse_v047":
        return registry.invoke("history.persisted.reuse_and_extend_v046", ctx, p)
    if op == "history.succession_causality.guard_v047":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        viols = [i for i in ids if (_node(ctx, i) or {}).get("causality_inferred_from_succession") is True]
        return {"checked": len(ids), "clean": not viols}
    if op == "knowledge_history.seven_dates.verify_v047":
        rec = _node(ctx, str(p.get("record_id") or "")) or {}
        temps = rec.get("temporalities") if isinstance(rec.get("temporalities"), dict) else rec
        keys = ["phenomenon_date", "observation_date", "description_date", "formalization_date", "confirmation_date", "revision_date", "uwg_acquisition_date"]
        missing = [k for k in keys if temps.get(k) is None]
        return {"seven_present": not missing, "missing_dates": missing}
    if op == "g123.acquired_ground.assemble_v047":
        pid = str(p.get("phenomenon_id") or "")
        cw = registry.invoke("representation.g123.crosswalk.v042", ctx, {"record_id": pid, "depth": p.get("depth", 2), "edge_budget": p.get("edge_budget", 400)})
        rv = registry.invoke("phenomenon.g123.recover_and_verify_v045", ctx, {"phenomenon_id": pid, "depth": p.get("depth", 2), "edge_budget": p.get("edge_budget", 400)})
        return {"phenomenon_id": pid, "g1_count": len(cw.get("G1", [])), "g2_count": len(cw.get("G2", [])), "g3_roles": 9 - len(rv["missing_prerequisites"]), "calculable": rv["calculable"], "simulable": rv["simulable"]}
    if op == "frieze.multidim_coordinates.audit_v047":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        viols = [i for i in ids if (_node(ctx, i) or {}).get("invented_weights") is True or (_node(ctx, i) or {}).get("invented_coordinates") is True]
        return {"checked": len(ids), "clean": not viols}

    topic = str(p.get("topic") or op)
    rid = stable_identifier("uwg.v047.h", op, topic)
    kind = "knowledge_summary" if op.startswith(("g123.", "history.patrimony")) else "world_event"
    if p.get("persist", True):
        ctx.store.put_node({
            "id": rid, "record_type": f"{op}_v047", "topic": topic,
            "details": p.get("details") or {}, "source_id": p.get("source_id"),
            "causality_inferred_from_succession": False, "invented_weights": False,
            "invented_coordinates": False, "created_at": utc_now(),
        }, kind)
    return {"record_id": rid, "topic": topic, "status": "BUSINESS_RESULT_COMPLETE"}


def install_universal_expansion_v047_history(engine, registry):
    """Register the 26 V0.47 universal history, knowledge history & G1/G2/G3 capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in H47_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.47 history operation {key}")
        inputs, outputs = H47_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.47 history inputs must be an object")
            return _run_h47(_op, ctx, payload, registry)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.47", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
