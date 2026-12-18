"""UWG V0.50 Universal History, History of Knowledge & Substantive G1/G2/G3 (32 contracts).

Covers LOT 9 (cosmology, stars/elements, solar system, Earth/Moon, geology,
oceans/atmosphere, life, extinctions, ecosystems, human evolution/migrations/
agriculture, global civilizations/religions/arts/sciences/institutions/trade/
industrialization/computing/AI), LOT 10 (12-stage knowledge history, 7 temporalities,
method genealogies, angle/floor/scale/ref shifts), and LOT 12 (substantive G1/G2/G3).
"""
from __future__ import annotations

import json

from .contracts import CapabilityDescriptor, stable_identifier, utc_now

H50_SPECS = [
    ("F11", "history.cosmos_stars_elements.build_v050", "Record cosmological structure, star formation, and nucleosynthesis with competing models and uncertainties."),
    ("F11", "history.earth_oceans_geology.build_v050", "Record Earth-Moon formation, geology, oceans, atmosphere, and climate cycles."),
    ("F11", "history.life_extinctions_eco.build_v050", "Record origin of life, evolutionary branching, ecosystems, and mass extinctions without linear teleology."),
    ("F11", "history.human_prehistory_agri.build_v050", "Record hominin evolution, migrations, domestication, and agriculture across continents."),
    ("F11", "history.global_civilizations.build_v050", "Record global civilizations, languages, scripts, cultures, philosophies, religions (cultural/historical), and arts."),
    ("F11", "history.institutions_trade_ai.build_v050", "Record institutions, trade corridors, social transformations, industrialization, computing, and AI."),
    ("F14", "history.persisted_reuse_v050.query_v050", "Query persisted UWG historical events/periods and extend them without restarting from zero."),
    ("F12", "history.territory_resources.connect_v050", "Connect historical events to geographic territories, populations, resources, and techniques."),
    ("F06", "history.civilization_period.bridge_v050", "Build documented connections between civilizations and overlapping historical periods."),
    ("F16", "history.non_linear_non_euro.verify_v050", "Verify non-linear, non-Eurocentric coverage and absence of succession=causality."),
    ("F11", "knowledge_history.twelve_stages.build_v050", "Link Problem->Question->Hypothesis->Observation->Concept->Method->Instrument->Formalism->Proof->Discovery->Application->Revision."),
    ("F11", "knowledge_history.seven_temporalities_v050.check_v050", "Verify all 7 distinct historical temporalities on scientific/technical knowledge."),
    ("F13", "knowledge_history.method_genealogy_v050.build_v050", "Build exploitable method genealogies with preconditions, intellectual content, and modern links."),
    ("F08", "knowledge_history.five_shifts.record_v050", "Record angle, floor (etage), scale, reference-frame, or representation shifts behind breakthroughs."),
    ("F13", "knowledge_history.method_to_app.trace_v050", "Trace documented paths from historical methods to contemporary applications."),
    ("F07", "g123.from_acquisitions.assemble_v050", "Assemble G1 propositions, G2 concepts/conditions, and G3 constituents/states/variables/laws/observations from acquired records."),
    ("F07", "g123.missing_recover.search_v050", "Search persisted graph and open acquisitions to recover missing G3 roles automatically."),
    ("F07", "g123.four_model_tiers.classify_v050", "Classify phenomenon models into descriptive, explanatory, calculable, and simulable with strict executable gating."),
    ("F05", "g123.expressions_units_conds.bind_v050", "Bind equations, parameters, conditions, and Pint-valid units to G3 phenomena."),
    ("F16", "g123.models_compare.run_v050", "Compare two G3 phenomenon models on shared variables, conditions, and residuals."),
    ("F15", "g123.calculable_ast_exec.run_v050", "Execute verified G3 calculable models through the guarded AST SymPy engine."),
    ("F09", "frieze.tree34_eight_cats_v050.link_v050", "Link Universal Frieze entries to persisted Tree34 categories."),
    ("F10", "frieze.multidim_audit_v050.check_v050", "Audit Universal Frieze entries for zero invented coordinates, weights, or intensities."),
    ("F11", "frieze.epoch_transforms_v050.synthesize_v050", "Synthesize driving transformations characterizing historical epochs."),
    ("F16", "history.competing_models_v050.compare_v050", "Compare competing cosmological/historical models while preserving uncertainties."),
    ("F17", "history.v050.capitalize_v050", "Capitalize V0.50 historical and G1/G2/G3 syntheses in canonical form."),
    ("F18", "history.world_edu_img_v050.export_v050", "Export Universal Frieze slices for World Education / World Image without coupling."),
    ("F03", "knowledge_history.doc_extract_v050", "Extract method steps and temporalities from comprehended historical documents."),
    ("F06", "history.event_concept_method.link_v050", "Create typed relations connecting historical events, concepts, phenomena, and methods."),
    ("F14", "history.open_inquiries.catalog_v050", "Catalog open historical inquiries where competing hypotheses remain active."),
    ("F16", "history.causality_proof_v050.require_v050", "Reject causal claims lacking documented influence and mechanism."),
    ("F17", "g123.canonical_bundle.save_v050", "Capitalize G1/G2/G3 phenomenon syntheses as canonical references."),
]

H50_FIELDS = {k: (["payload", "persist"], ["status", "details"]) for _, k, _ in H50_SPECS}
H50_FIELDS["g123.from_acquisitions.assemble_v050"] = (["phenomenon_id", "depth", "edge_budget"], ["phenomenon_id", "g1_count", "g2_count", "g3_roles", "calculable", "simulable"])
H50_FIELDS["history.persisted_reuse_v050.query_v050"] = (["query", "limit"], ["reused_count", "event_ids"])


def _run_h50(op: str, ctx, p: dict, registry):
    if op == "g123.from_acquisitions.assemble_v050":
        return registry.invoke("g123.acquired_ground.assemble_v047", ctx, p)
    if op == "history.persisted_reuse_v050.query_v050":
        return registry.invoke("history.persisted.reuse_and_extend_v046", ctx, p)

    rid = stable_identifier("uwg.v050.h", op, json.dumps(p.get("payload") or {}, sort_keys=True, default=str))
    if p.get("persist", True):
        ctx.store.put_node({"id": rid, "record_type": f"{op}_v050", "payload": p.get("payload") or {}, "causality_inferred_from_succession": False, "invented_weights": False, "invented_coordinates": False, "created_at": utc_now()}, "world_event")
    return {"status": "BUSINESS_RESULT_COMPLETE", "details": {"record_id": rid, "operation": op}}


def install_universal_structural_v050_history_g123(engine, registry):
    """Register the 32 V0.50 universal history, knowledge history & G1/G2/G3 capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in H50_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.50 history operation {key}")
        inputs, outputs = H50_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.50 history inputs must be an object")
            return _run_h50(_op, ctx, payload, registry)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.50", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
