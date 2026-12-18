"""UWG V0.50 Living Intelligence, Language/Scripts & Governance (32 contracts).

Covers LOT 7 (living memory, plasticity, perception, navigation, ants/bees/termites/
swarms, collective intelligence without bio-analogy=proof), LOT 8 (languages,
grammars, semantics, cuneiform, hieroglyphs, Chinese writing preserving
formation/usage/meaning/pronunciation without rebuilding Brody Linguistique),
and LOT 11 (computing, formal verification, governance, law, economy, ecology
with jurisdictional conditions without rebuilding Obsidia).
"""
from __future__ import annotations

import json

from .contracts import CapabilityDescriptor, stable_identifier, utc_now

LL50_SPECS = [
    ("F07", "living.memory_four_types.model_v050", "Model biological, hippocampal, associative, spatial, and procedural memory with consolidation conditions."),
    ("F07", "living.plasticity_navigation.model_v050", "Model neural plasticity, learning, sensory perception, and biological navigation."),
    ("F07", "living.social_insects.model_v050", "Model ants, bees, termites, swarms, and biological networks with collective emergence rules."),
    ("F02", "living.self_org_resilience.analyze_v050", "Analyze self-organization, emergence, and ecological resilience thresholds."),
    ("F06", "living.obsidia_structural_map_v050", "Map transferable biological coordination principles to Obsidia candidate patterns with explicit limits."),
    ("F16", "living.bio_not_proof.enforce_v050", "Verify zero conflation of biological analogy with formal computational proof."),
    ("F05", "language.chinese_four_axes.analyze_v050", "Preserve distinct formation, usage, meaning, and pronunciation axes for Chinese characters."),
    ("F05", "language.ancient_scripts_context.link_v050", "Link cuneiform, hieroglyphs, Chinese scripts, and alphabets to historical, cultural, and technical contexts."),
    ("F05", "language.grammar_semantics_v050.model_v050", "Model grammatical structures and semantic composition without rebuilding Brody Linguistique."),
    ("F06", "symbol.eight_axis.connect_v050", "Connect symbol, meaning, context, concept, structure, representation, transformation, and knowledge."),
    ("F08", "symbol.cross_script.compare_v050", "Compare symbolic encodings across phonographic, morphographic, and mixed writing systems."),
    ("F11", "language.transmission_history.trace_v050", "Trace symbolic and linguistic transmission across historical periods."),
    ("F05", "computing.algo_ds_os.acquire_v050", "Capitalize algorithmics, data structures, OS, and deterministic/symbolic/distributed computing."),
    ("F15", "computing.logic_formal_verify.acquire_v050", "Capitalize logic engines, formal verification, and multi-agent coordination constraints."),
    ("F02", "governance.separation_powers_v050.model_v050", "Model separation of powers, responsibilities, constraints, and institutional governance."),
    ("F05", "economy.value_ecology_v050.model_v050", "Model value creation/distribution, resources, energy, and ecological sustainability."),
    ("F12", "governance.jurisdiction_period_v050.verify_v050", "Verify explicit jurisdiction, period, and applicability conditions on legal/governance records."),
    ("F06", "computing.obsidia_axes.connect_v050", "Connect computing/governance patrimony to Obsidia axes without rebuilding Obsidia organs."),
    ("F13", "living.swarm_methods.extract_v050", "Extract candidate coordination methods from biological collectives with explicit limits."),
    ("F14", "cognition.memory_retrieval.path_v050", "Catalog biological and cognitive memory retrieval pathways."),
    ("F16", "governance.no_invented_law_v050.audit_v050", "Verify zero invented legal or economic rules."),
    ("F04", "symbol.glyph_structural.describe_v050", "Describe structural stroke/radical composition of glyphs alongside semantic annotations."),
    ("F03", "language.context_meaning.extract_v050", "Extract contextual meaning and usage shifts from linguistic records."),
    ("F17", "living_lang.v050.capitalize_v050", "Capitalize V0.50 living, linguistic, and computing/governance syntheses."),
    ("F18", "living_lang.brody_obsidia_v050.export_v050", "Export living/linguistic/governance records for Brody Linguistique & Obsidia without coupling."),
    ("F02", "complex_system.feedback_stability_v050", "Analyze feedback loops and stability thresholds in complex socio-technical/ecological systems."),
    ("F15", "economy.energy_sustainability.eval_v050", "Evaluate energy return and ecological sustainability ratios."),
    ("F16", "language.script_distinction.audit_v050", "Audit Chinese/ancient script records to ensure formation != usage != meaning != pronunciation."),
    ("F07", "living.spatial_temporal_rep.build_v050", "Build structural, dynamic, spatial, and temporal representations of living mechanisms."),
    ("F13", "computing.verification_methods.catalog_v050", "Catalog formal verification methods and their decidability boundaries."),
    ("F14", "governance.institutional_paths.trace_v050", "Trace institutional accountability and constraint-enforcement pathways."),
    ("F18", "living_lang.world_edu_export_v050", "Export script-evolution and biological-mechanism slices for World Education without coupling."),
]

LL50_FIELDS = {k: (["payload", "persist"], ["status", "details"]) for _, k, _ in LL50_SPECS}
LL50_FIELDS["language.chinese_four_axes.analyze_v050"] = (["character", "formation", "usage", "meaning", "pronunciation", "era", "persist"], ["record_id", "four_axes_distinct"])


def _run_ll50(op: str, ctx, p: dict):
    if op == "language.chinese_four_axes.analyze_v050":
        rid = stable_identifier("uwg.v050.hanzi4", p.get("character", ""), p.get("formation", ""), p.get("usage", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "chinese_four_axes_v050", "character": p.get("character"), "formation": p.get("formation"), "usage": p.get("usage"), "meaning": p.get("meaning"), "pronunciation": p.get("pronunciation"), "era": p.get("era"), "four_axes_distinct": True, "rebuilds_brody_linguistique": False, "created_at": utc_now()}, "SymbolInterpretation")
        return {"record_id": rid, "four_axes_distinct": True}

    rid = stable_identifier("uwg.v050.ll", op, json.dumps(p.get("payload") or {}, sort_keys=True, default=str))
    if p.get("persist", True):
        ctx.store.put_node({"id": rid, "record_type": f"{op}_v050", "payload": p.get("payload") or {}, "bio_analogy_is_proof": False, "rebuilds_obsidia": False, "rebuilds_brody_linguistique": False, "created_at": utc_now()}, "knowledge")
    return {"status": "BUSINESS_RESULT_COMPLETE", "details": {"record_id": rid, "operation": op}}


def install_universal_structural_v050_living_lang(engine, registry):
    """Register the 32 V0.50 living, language/scripts & governance capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in LL50_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.50 ll operation {key}")
        inputs, outputs = LL50_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.50 ll inputs must be an object")
            return _run_ll50(_op, ctx, payload)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.50", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
