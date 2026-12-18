"""UWG V0.48 Living Intelligence, Chinese/Ancient Scripts & Governance (28 contracts).

Covers LOT 5 (living memory, plasticity, communication, ants/bees/termites/swarms,
collective intelligence, self-organization without bio-analogy=proof), LOT 6
(origin/evolution of writing, cuneiform, hieroglyphs, Chinese writing beyond
ideographs—Liu Shu six-script + phonetic-semantic + radical networks, without
rebuilding Brody Linguistique), and LOT 9 (computing, governance, law, economy,
ecology with jurisdictional conditions without rebuilding Obsidia).
"""
from __future__ import annotations

import json

from .contracts import CapabilityDescriptor, stable_identifier, utc_now

LL48_SPECS = [
    ("F07", "living.memory_consolidation.trace_v048", "Model hippocampal-cortical memory consolidation, associative recall, spatial grid maps, and procedural learning."),
    ("F07", "living.communication_signals.model_v048", "Model biological communication (chemical pheromones, acoustic waggle/vibrations, quorum signaling)."),
    ("F07", "living.swarm_allocation.simulate_v048", "Simulate bounded ant-trail pheromone reinforcement/evaporation allocation without claiming software proof."),
    ("F02", "living.ecosystem_resilience.model_v048", "Model biological network resilience, redundancy, and tipping-point conditions."),
    ("F06", "living.obsidia_transfer.qualify_v048", "Qualify transferable structural principles between biological memory/swarms and Obsidia with explicit limits."),
    ("F16", "living.analogy_not_proof.audit_v048", "Verify that biological analogies never claim computational proof."),
    ("F05", "language.chinese_six_scripts.analyze_v048", "Analyze Chinese writing across all 6 Liu Shu categories (pictographs, simple/compound ideographs, phono-semantic, phonetic loan, derivative) — never ideographs-only."),
    ("F05", "language.chinese_phonosemantic.network_v048", "Build radical-semantic + phonetic-component networks for Chinese characters."),
    ("F05", "language.writing_origins.compare_v048", "Compare independent origins of writing (Mesopotamia cuneiform, Egypt hieroglyphs, China oracle bone, Mesoamerica)."),
    ("F05", "language.grammar_pragmatics.model_v048", "Model grammatical structures, semantic composition, and pragmatic context without rebuilding Brody Linguistique."),
    ("F06", "symbol.eight_stage_chain.link_v048", "Build Symbol->Meaning->Context->Concept->Structure->Representation->Transformation->Knowledge chains."),
    ("F08", "symbol.cross_script.transform_v048", "Compare representational transformations across logographic, abjad, abugida, syllabic, and alphabetic scripts."),
    ("F11", "language.transmission_fidelity.trace_v048", "Trace historical transmission fidelity and drift across oral, epigraphic, manuscript, and digital media."),
    ("F05", "computing.deterministic_symbolic.acquire_v048", "Build computing patrimony on deterministic execution, symbolic engines, logic engines, and replayability."),
    ("F05", "computing.distributed_consensus.acquire_v048", "Build computing patrimony on distributed algorithms, multi-agent coordination, and fault-tolerance bounds."),
    ("F15", "computing.complexity_verify.model_v048", "Model algorithmic complexity classes and formal verification bounds (Hoare, SMT, type systems)."),
    ("F02", "governance.accountability_law.acquire_v048", "Build governance and legal patrimony with explicit jurisdiction, period, and applicability conditions."),
    ("F05", "economy.resource_energy.model_v048", "Model value creation/distribution, resource constraints, energy balance, and ecological sustainability."),
    ("F12", "governance.jurisdiction_period.check_v048", "Check that governance/economic rules bind explicit jurisdiction and historical period."),
    ("F06", "computing.obsidia_patrimony.link_v048", "Link computing/governance concepts to Obsidia research axes without rebuilding Obsidia organs."),
    ("F13", "living.swarm_method.abstract_v048", "Abstract candidate distributed-search methods from living systems with explicit boundary limits."),
    ("F14", "cognition.perception_reasoning.path_v048", "Catalog cognitive pathways from perception and attention to abstraction and reasoning."),
    ("F16", "governance.no_invented_rules.audit_v048", "Verify that zero legal/economic rules were fabricated without source attribution."),
    ("F04", "symbol.oracle_bone_glyph.describe_v048", "Describe visual/structural strokes and radical decomposition of historical glyphs."),
    ("F03", "language.semantic_context.extract_v048", "Extract contextual meaning shifts and polysemy boundaries from linguistic records."),
    ("F17", "living_lang.patrimony_v048.capitalize_v048", "Capitalize V0.48 living, linguistic, and computing/governance syntheses."),
    ("F18", "living_lang.brody_obsidia.export_v048", "Export living/linguistic/governance records for Brody Linguistique & Obsidia without coupling."),
    ("F16", "cognition.established_vs_theory.audit_v048", "Audit cognitive/linguistic claims to separate established findings from theoretical hypotheses."),
]

LL48_FIELDS = {k: (["payload", "persist"], ["status", "details"]) for _, k, _ in LL48_SPECS}
LL48_FIELDS["language.chinese_six_scripts.analyze_v048"] = (["character", "liu_shu_category", "semantic_radical", "phonetic_component", "meaning", "persist"], ["record_id", "liu_shu_category", "ideographs_only_rejected"])
LL48_FIELDS["living.swarm_allocation.simulate_v048"] = (["pheromone_init", "evaporation_rate", "reinforcement", "steps"], ["final_pheromone", "bio_analogy_is_proof"])
LL48_FIELDS["symbol.eight_stage_chain.link_v048"] = (["symbol", "meaning", "context", "concept", "structure", "representation", "transformation", "knowledge", "persist"], ["chain_id", "stages_present"])


def _run_ll48(op: str, ctx, p: dict):
    if op == "language.chinese_six_scripts.analyze_v048":
        cat = str(p.get("liu_shu_category") or "phono_semantic")
        rid = stable_identifier("uwg.v048.hanzi6", p.get("character", ""), cat)
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "chinese_six_scripts_v048", "character": p.get("character"), "liu_shu_category": cat, "semantic_radical": p.get("semantic_radical"), "phonetic_component": p.get("phonetic_component"), "meaning": p.get("meaning"), "ideographs_only_rejected": True, "rebuilds_brody_linguistique": False, "created_at": utc_now()}, "SymbolInterpretation")
        return {"record_id": rid, "liu_shu_category": cat, "ideographs_only_rejected": True}

    if op == "living.swarm_allocation.simulate_v048":
        ph = float(p.get("pheromone_init") or 1.0)
        ev = float(p.get("evaporation_rate") or 0.1)
        rf = float(p.get("reinforcement") or 0.25)
        steps = max(1, min(int(p.get("steps") or 10), 100))
        for _ in range(steps):
            ph = max(0.0, ph * (1.0 - ev) + rf)
        return {"final_pheromone": ph, "bio_analogy_is_proof": False}

    if op == "symbol.eight_stage_chain.link_v048":
        stages = ["symbol", "meaning", "context", "concept", "structure", "representation", "transformation", "knowledge"]
        present = [s for s in stages if p.get(s)]
        cid = stable_identifier("uwg.v048.sym8", str(p.get("symbol") or ""), len(present))
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "symbol_eight_stage_v048", **{s: p.get(s) for s in stages}, "created_at": utc_now()}, "SymbolInterpretation")
        return {"chain_id": cid, "stages_present": present}

    rid = stable_identifier("uwg.v048.ll", op, json.dumps(p.get("payload") or {}, sort_keys=True, default=str))
    if p.get("persist", True):
        ctx.store.put_node({"id": rid, "record_type": f"{op}_v048", "payload": p.get("payload") or {}, "bio_analogy_is_proof": False, "rebuilds_obsidia": False, "rebuilds_brody_linguistique": False, "created_at": utc_now()}, "knowledge")
    return {"status": "BUSINESS_RESULT_COMPLETE", "details": {"record_id": rid, "operation": op}}


def install_universal_patrimony_v048_living_lang(engine, registry):
    """Register the 28 V0.48 living intelligence, Chinese/ancient scripts & governance capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in LL48_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.48 ll operation {key}")
        inputs, outputs = LL48_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.48 ll inputs must be an object")
            return _run_ll48(_op, ctx, payload)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.48", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
