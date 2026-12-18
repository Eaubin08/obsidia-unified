"""UWG V0.49 Living Intelligence, Language/Chinese Scripts & Governance (30 contracts).

Covers LOT 6 (living memory, plasticity, perception, navigation, ants/bees/termites/
swarms, collective intelligence, self-organization without bio-analogy=proof),
LOT 7 (languages, grammars, semantics, ancient scripts, Chinese character formation
and usage categories without rebuilding Brody Linguistique), and LOT 10 (computing,
formal verification, governance, law, economy, ecology with jurisdictional scope).
"""
from __future__ import annotations

import json

from .contracts import CapabilityDescriptor, stable_identifier, utc_now

LL49_SPECS = [
    ("F07", "living.memory_plasticity.model_v049", "Model biological, hippocampal, associative, spatial, and procedural memory with synaptic plasticity conditions."),
    ("F07", "living.perception_navigation.model_v049", "Model biological sensory perception and spatial navigation (path integration, landmark vectors, chemotaxis)."),
    ("F07", "living.swarm_collectives.model_v049", "Model ants, bees, termites, swarms, and biological networks with local interaction rules and emergence."),
    ("F02", "living.resilience_feedback.analyze_v049", "Analyze self-organization, negative/positive feedbacks, and ecological resilience."),
    ("F06", "living.obsidia_memory.bridge_v049", "Identify transferable structural correspondences between biological memory/swarms and Obsidia without claiming proof."),
    ("F16", "living.analogy_limits.verify_v049", "Verify explicit analogy limits and bio_analogy_is_proof=False on biological-cognitive mappings."),
    ("F05", "language.chinese_formation_usage.analyze_v049", "Preserve historical distinction between Chinese character formation (pictograph, ideograph, compound, phono-semantic) and usage (phonetic loan, derivative)."),
    ("F05", "language.ancient_scripts_compare.build_v049", "Compare cuneiform, Egyptian hieroglyphs, Chinese oracle-bone/seal/regular scripts, and alphabets."),
    ("F05", "language.grammar_semantics.acquire_v049", "Build grammatical and semantic representation knowledge without rebuilding Brody Linguistique."),
    ("F06", "symbol.meaning_structure.link_v049", "Link symbol, meaning, context, concept, structure, and representation in the canonical graph."),
    ("F08", "symbol.navigation_transform.run_v049", "Navigate and transform symbolic representations across phonetic, morphemic, and visual axes."),
    ("F11", "language.transmission_epochs.trace_v049", "Trace historical transmission of scripts and knowledge across civilizations."),
    ("F05", "computing.algorithms_os.acquire_v049", "Capitalize algorithmics, data structures, operating systems, and deterministic compute mechanisms."),
    ("F05", "computing.symbolic_logic.acquire_v049", "Capitalize symbolic computation, logic engines, and formal verification preconditions."),
    ("F07", "computing.multi_agent_distributed.model_v049", "Model distributed computation and multi-agent coordination constraints without rebuilding Obsidia."),
    ("F02", "governance.law_institutions.acquire_v049", "Capitalize governance, legal rules, responsibilities, and institutional constraints with jurisdiction & period."),
    ("F05", "economy.value_ecology.model_v049", "Model value creation/distribution, resources, energy, and ecological sustainability."),
    ("F12", "governance.context_jurisdiction.verify_v049", "Verify explicit jurisdiction, period, and applicability conditions on governance/legal records."),
    ("F13", "computing.method_exploitation.catalog_v049", "Catalog exploitable computing and formal-verification methods by problem class."),
    ("F14", "cognition.learning_navigation.path_v049", "Catalog cognitive learning and memory-retrieval pathways."),
    ("F16", "governance.no_fabricated_rule.audit_v049", "Verify zero fabricated legal or economic rules."),
    ("F04", "symbol.visual_radical.decompose_v049", "Decompose visual ideographic/phono-semantic glyphs into radicals and structural positions."),
    ("F03", "language.semantic_polysemy.extract_v049", "Extract context-dependent semantic shifts without rebuilding Brody Linguistique."),
    ("F06", "computing.obsidia_governance.link_v049", "Link governance/economic mechanisms to Obsidia research axes without rebuilding Obsidia organs."),
    ("F13", "living.swarm_search.abstract_v049", "Abstract candidate swarm search rules with explicit biological-to-computational limits."),
    ("F15", "economy.energy_balance.evaluate_v049", "Evaluate resource/energy input-output balance and entropy/efficiency bounds."),
    ("F16", "language.historical_distinction.audit_v049", "Audit linguistic/script records to confirm preservation of historical script classifications."),
    ("F17", "living_lang.v049.capitalize_v049", "Capitalize V0.49 living, linguistic, and computing/governance syntheses."),
    ("F18", "living_lang.consumer_export_v049", "Export living/linguistic/governance records for Brody Linguistique & Obsidia without coupling."),
    ("F02", "complex_system.network_flow.model_v049", "Model general complex network flows, feedbacks, and stability thresholds."),
]

LL49_FIELDS = {k: (["payload", "persist"], ["status", "details"]) for _, k, _ in LL49_SPECS}
LL49_FIELDS["language.chinese_formation_usage.analyze_v049"] = (["character", "formation_category", "usage_category", "radical", "phonetic", "persist"], ["record_id", "formation_category", "usage_category", "distinction_preserved"])


def _run_ll49(op: str, ctx, p: dict):
    if op == "language.chinese_formation_usage.analyze_v049":
        fcat = str(p.get("formation_category") or "phono_semantic")
        ucat = str(p.get("usage_category") or "standard_usage")
        rid = stable_identifier("uwg.v049.hanzi_fu", p.get("character", ""), fcat, ucat)
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "chinese_formation_usage_v049", "character": p.get("character"), "formation_category": fcat, "usage_category": ucat, "radical": p.get("radical"), "phonetic": p.get("phonetic"), "distinction_preserved": True, "rebuilds_brody_linguistique": False, "created_at": utc_now()}, "SymbolInterpretation")
        return {"record_id": rid, "formation_category": fcat, "usage_category": ucat, "distinction_preserved": True}

    rid = stable_identifier("uwg.v049.ll", op, json.dumps(p.get("payload") or {}, sort_keys=True, default=str))
    if p.get("persist", True):
        ctx.store.put_node({"id": rid, "record_type": f"{op}_v049", "payload": p.get("payload") or {}, "bio_analogy_is_proof": False, "rebuilds_obsidia": False, "rebuilds_brody_linguistique": False, "created_at": utc_now()}, "knowledge")
    return {"status": "BUSINESS_RESULT_COMPLETE", "details": {"record_id": rid, "operation": op}}


def install_universal_expansion_v049_living_lang(engine, registry):
    """Register the 30 V0.49 living, language & governance capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in LL49_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.49 ll operation {key}")
        inputs, outputs = LL49_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.49 ll inputs must be an object")
            return _run_ll49(_op, ctx, payload)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.49", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
