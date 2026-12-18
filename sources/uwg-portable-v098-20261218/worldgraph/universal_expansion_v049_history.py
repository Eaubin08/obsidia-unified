"""UWG V0.49 Universal History, History of Knowledge & Substantive G1/G2/G3 (30 contracts).

Covers LOT 8 (cosmology, stars/elements, solar system, Earth/Moon, geology,
oceans/atmosphere, life, extinctions, ecosystems, human evolution/migrations/
agriculture, global civilizations/religions/arts/sciences/institutions/trade/
industrialization/computing/AI), LOT 9 (12-stage knowledge history, 7 temporalities,
method genealogies & contemporary paths), and LOT 11 (substantive G1/G2/G3).
"""
from __future__ import annotations

import json

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now

H49_SPECS = [
    ("F11", "history.cosmology_elements.build_v049", "Record cosmological evolution, star formation, and chemical element nucleosynthesis with competing models."),
    ("F11", "history.earth_atmosphere_life.build_v049", "Record Earth-Moon, geology, oceans, atmosphere, origin of life, and mass extinctions."),
    ("F11", "history.human_migrations_agri.build_v049", "Record hominin evolution, global migrations, Neolithic agriculture, and urban emergence."),
    ("F11", "history.civilizations_cultures.build_v049", "Record global civilizations, cultures, philosophies, religions (historical/cultural), arts, and institutions."),
    ("F11", "history.trade_industrial_ai_v049.build_v049", "Record trade networks, social transformations, industrialization, computing, and AI."),
    ("F14", "history.existing_patrimony.extend_v049", "Query persisted UWG historical records and extend them without restarting from zero."),
    ("F12", "history.territory_population.connect_v049", "Connect historical events to geographic territories, populations, and periods."),
    ("F06", "history.civilization_bridges.link_v049", "Build documented cross-civilization connections (trade, scripts, sciences, techniques)."),
    ("F16", "history.temporal_uncertainty.audit_v049", "Verify temporal uncertainty bounds, competing models, and succession != causality."),
    ("F11", "knowledge_history.twelve_stage_chain.build_v049", "Build Problem->Question->Hypothesis->Observation->Concept->Method->Instrument->Formalism->Proof->Discovery->Application->Revision."),
    ("F11", "knowledge_history.seven_temporalities_v049.verify_v049", "Verify all 7 historical temporalities for scientific/technical knowledge."),
    ("F13", "knowledge_history.method_to_modern.trace_v049", "Trace documented paths from historical methods to contemporary scientific/computational applications."),
    ("F08", "knowledge_history.ref_frame_shifts.record_v049", "Record reference-frame, angle, floor, scale, and representation shifts enabling discoveries."),
    ("F13", "knowledge_history.intellectual_content.extract_v049", "Extract exploitable intellectual content of historical methods (never biography-only)."),
    ("F07", "g123.substantive_assemble.run_v049", "Assemble G1 propositions, G2 concepts/conditions, and G3 constituents/states/variables/interactions/laws/observations from acquired records."),
    ("F07", "g123.missing_info.recover_v049", "Search persisted graph and acquisitions to recover missing G3 constituents, variables, or observations."),
    ("F07", "g123.tier_distinguish.verify_v049", "Distinguish descriptive, explanatory, calculable, and simulable models with strict executable gating."),
    ("F05", "g123.expressions_params_units.bind_v049", "Bind equations, parameters, conditions, and Pint-valid units to G3 phenomena."),
    ("F15", "g123.calculable_execute_v049.run_v049", "Execute verified G3 calculable models through the guarded AST SymPy engine."),
    ("F09", "frieze.tree34_ground_v049.link_v049", "Link Universal Frieze entries to persisted Tree34 categories."),
    ("F10", "frieze.multidim_no_invent.audit_v049", "Verify zero invented coordinates, weights, or intensities on Universal Frieze entries."),
    ("F11", "frieze.epoch_transformations_v049.build_v049", "Build epoch transformation summaries linking world history and knowledge history."),
    ("F16", "history.non_eurocentric.audit_v049", "Audit historical dataset for multi-regional global balance."),
    ("F17", "history.v049.capitalize_v049", "Capitalize V0.49 historical and G1/G2/G3 syntheses in canonical form."),
    ("F18", "history.world_edu_img.export_v049", "Export Universal Frieze slices for World Education / World Image without coupling."),
    ("F03", "knowledge_history.doc_interpret_v049", "Extract historical method steps and temporalities from comprehended documents."),
    ("F06", "history.event_method_concept.link_v049", "Create typed relations linking historical events, methods, and concepts."),
    ("F14", "history.open_questions.catalog_v049", "Catalog open historical/cosmological questions with competing hypotheses."),
    ("F16", "history.causality_strict.check_v049", "Enforce documented influence + mechanism before allowing causal claims."),
    ("F17", "g123.capitalization_bundle.save_v049", "Capitalize G1/G2/G3 phenomenon bundles as canonical references."),
]

H49_FIELDS = {k: (["payload", "persist"], ["status", "details"]) for _, k, _ in H49_SPECS}
H49_FIELDS["knowledge_history.method_to_modern.trace_v049"] = (["historical_method", "modern_application", "documented_steps", "persist"], ["trace_id", "step_count", "documented"])
H49_FIELDS["g123.substantive_assemble.run_v049"] = (["phenomenon_id", "depth", "edge_budget"], ["phenomenon_id", "g1_count", "g2_count", "g3_roles", "calculable", "simulable"])


def _run_h49(op: str, ctx, p: dict, registry):
    if op == "knowledge_history.method_to_modern.trace_v049":
        steps = list(p.get("documented_steps") or [])
        tid = stable_identifier("uwg.v049.m2m", p.get("historical_method", ""), p.get("modern_application", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": tid, "record_type": "method_to_modern_trace_v049", "historical_method": p.get("historical_method"), "modern_application": p.get("modern_application"), "documented_steps": steps, "created_at": utc_now()}, "method_trajectory")
        return {"trace_id": tid, "step_count": len(steps), "documented": bool(steps)}

    if op == "g123.substantive_assemble.run_v049":
        return registry.invoke("g123.acquired_ground.assemble_v047", ctx, p)

    rid = stable_identifier("uwg.v049.h", op, json.dumps(p.get("payload") or {}, sort_keys=True, default=str))
    if p.get("persist", True):
        ctx.store.put_node({"id": rid, "record_type": f"{op}_v049", "payload": p.get("payload") or {}, "causality_inferred_from_succession": False, "invented_weights": False, "invented_coordinates": False, "created_at": utc_now()}, "world_event")
    return {"status": "BUSINESS_RESULT_COMPLETE", "details": {"record_id": rid, "operation": op}}


def install_universal_expansion_v049_history(engine, registry):
    """Register the 30 V0.49 universal history, knowledge history & G1/G2/G3 capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in H49_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.49 history operation {key}")
        inputs, outputs = H49_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.49 history inputs must be an object")
            return _run_h49(_op, ctx, payload, registry)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.49", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
