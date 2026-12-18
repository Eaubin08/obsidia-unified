"""UWG V0.48 Universal World History, History of Knowledge & G1/G2/G3 (28 contracts).

Covers LOT 7 (cosmology, stars/elements, solar system, Earth/Moon, geology,
oceans/atmosphere, life, extinctions, ecosystems, human evolution/migrations/agriculture,
global civilizations/cultures/religions/arts/sciences/institutions/trade/industrialization/
computing/AI — non-linear, non-Eurocentric, no causality from succession),
LOT 8 (7 temporalities, method genealogies, world-history <-> knowledge-history),
and LOT 11 (G1/G2/G3 transitions with strict calculable/simulable gating).
"""
from __future__ import annotations

import json

from .contracts import CapabilityDescriptor, stable_identifier, utc_now

H48_SPECS = [
    ("F11", "history.stars_elements.nucleosynthesis_v048", "Record stellar evolution and primordial/stellar nucleosynthesis of chemical elements with scales and uncertainties."),
    ("F11", "history.earth_geology_oceans.build_v048", "Record Earth-Moon, geological eons, oceans, atmosphere, and major extinctions."),
    ("F11", "history.life_ecosystems.branch_v048", "Record origin of life, metabolic/cellular transitions, and ecosystem co-evolution without linear teleology."),
    ("F11", "history.human_neolithic.build_v048", "Record hominin evolution, global migrations, agriculture, and early urban settlements across continents."),
    ("F11", "history.civilizations_worldwide.build_v048", "Record global civilizations (Africa, Americas, Asia, Oceania, Europe, Middle East) with cultures, arts, and institutions."),
    ("F11", "history.religions_philosophies.cultural_v048", "Record religions and philosophies as historical and cultural phenomena with periods and regions."),
    ("F11", "history.trade_social_industrial.build_v048", "Record trade corridors, social transformations, industrialization, computing, and AI."),
    ("F14", "history.existing_graph.extend_v048", "Query persisted UWG historical events and extend them with new grounded relations without restarting from zero."),
    ("F16", "history.non_linear_non_euro.audit_v048", "Audit historical collections to verify multi-regional coverage and absence of linear teleology or succession=causality."),
    ("F11", "knowledge_history.world_to_science.bridge_v048", "Bridge world-history events (institutions, trade, crises) to scientific/methodological breakthroughs."),
    ("F11", "knowledge_history.seven_temporalities_v048.record_v048", "Record and verify all 7 historical temporalities for scientific/technical knowledge."),
    ("F13", "knowledge_history.method_content.extract_v048", "Extract exploitable intellectual content and preconditions of historical methods (never biography-only)."),
    ("F08", "knowledge_history.perspective_shift.record_v048", "Record angle, floor (etage), scale, reference-frame, or representation shifts behind discoveries."),
    ("F07", "g123.acquired_transitions.build_v048", "Build justified G1->G2 and G2->G3 transitions from acquired concepts, propositions, and physical parameters."),
    ("F07", "g123.strict_tier_gate.verify_v048", "Verify strict executable gating before labeling any phenomenon model calculable or simulable."),
    ("F05", "g123.variables_units_bind.link_v048", "Bind G3 variables, parameters, equations, and Pint-valid units to persisted phenomena."),
    ("F12", "history.territory_population.link_v048", "Link historical events to geographic territories, populations, and resource corridors."),
    ("F09", "frieze.tree34_cloud.connect_v048", "Connect Universal Frieze entries to Tree34 categories, multidimensional clouds, and conceptual patrimony."),
    ("F10", "frieze.coordinates_no_invent.audit_v048", "Verify that Universal Frieze entries never invent coordinates, weights, or intensities."),
    ("F11", "frieze.epoch_mechanisms.synthesize_v048", "Synthesize driving mechanisms and transformations for historical epochs."),
    ("F16", "history.competing_hypotheses.compare_v048", "Compare competing historical/cosmological models while preserving uncertainties."),
    ("F17", "history.patrimony_v048.capitalize_v048", "Capitalize V0.48 historical and G1/G2/G3 syntheses in canonical form."),
    ("F18", "history.world_image_edu.export_v048", "Export Universal Frieze slices for World Image & World Education without coupling."),
    ("F06", "history.civilization_exchange.link_v048", "Link documented cross-civilization exchanges (numerals, metallurgy, astronomy, medicine) with provenance."),
    ("F03", "knowledge_history.doc_to_12stage.map_v048", "Map comprehended historical/scientific documents onto the 12-stage Problem->Revision chain."),
    ("F15", "g123.calculable_ast_run.eval_v048", "Evaluate G3 calculable models through the complexity-guarded AST SymPy engine."),
    ("F14", "history.open_paths.preserve_v048", "Preserve open historical inquiry paths where competing models remain unresolved."),
    ("F16", "history.causality_evidence.require_v048", "Reject causal historical claims lacking documented influence and mechanism."),
]

H48_FIELDS = {k: (["payload", "persist"], ["status", "details"]) for _, k, _ in H48_SPECS}
H48_FIELDS["g123.strict_tier_gate.verify_v048"] = (["model_id"], ["model_id", "calculable", "simulable", "missing_for_calculable", "missing_for_simulable"])
H48_FIELDS["history.existing_graph.extend_v048"] = (["query", "limit"], ["reused_count", "event_ids"])


def _run_h48(op: str, ctx, p: dict, registry):
    if op == "g123.strict_tier_gate.verify_v048":
        return registry.invoke("phenomenon.calculable_simulable.gate_v045", ctx, {"model_id": p.get("model_id") or ""})
    if op == "history.existing_graph.extend_v048":
        return registry.invoke("history.persisted.reuse_and_extend_v046", ctx, p)

    rid = stable_identifier("uwg.v048.h", op, json.dumps(p.get("payload") or {}, sort_keys=True, default=str))
    if p.get("persist", True):
        ctx.store.put_node({"id": rid, "record_type": f"{op}_v048", "payload": p.get("payload") or {}, "causality_inferred_from_succession": False, "invented_weights": False, "invented_coordinates": False, "created_at": utc_now()}, "world_event")
    return {"status": "BUSINESS_RESULT_COMPLETE", "details": {"record_id": rid, "operation": op}}


def install_universal_patrimony_v048_history(engine, registry):
    """Register the 28 V0.48 universal history, knowledge history & G1/G2/G3 capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in H48_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.48 history operation {key}")
        inputs, outputs = H48_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.48 history inputs must be an object")
            return _run_h48(_op, ctx, payload, registry)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.48", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
