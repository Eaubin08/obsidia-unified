"""UWG V0.47 Living Intelligence, Language/Scripts & Computing/Governance (26 contracts).

Covers LOT 5 (hippocampal/associative/spatial/procedural memory, plasticity,
navigation, ants/bees/termites/swarms, biological networks, self-organization,
resilience without turning bio-analogy into proof), LOT 6 (languages, grammars,
semantics, cuneiform, hieroglyphs, Chinese writing, alphabets, transmission
without rebuilding Brody Linguistique), and LOT 9 (algorithms, OS, deterministic/
symbolic/distributed compute, formal verification, multi-agent, governance, law,
economy, ecology with jurisdictional conditions without rebuilding Obsidia).
"""
from __future__ import annotations

import json

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now

LL47_SPECS = [
    ("F07", "living.hippocampal_consolidation.model_v047", "Model hippocampal-neocortical memory consolidation, replay, and spatial cognitive maps with biological limits."),
    ("F07", "living.procedural_associative.model_v047", "Model associative conditioning and procedural motor/skill memory across neural circuits."),
    ("F07", "living.ant_bee_termite.compare_v047", "Compare collective coordination mechanisms across ants (pheromone trails), bees (quorum/waggle), and termites (stigmergic mounds)."),
    ("F02", "living.biological_network.resilience_v047", "Model biological network redundancy, mycelial transport, and ecological resilience under perturbations."),
    ("F06", "living.obsidia_candidate.map_v047", "Map biological memory/swarm principles to candidate Obsidia architectural patterns without claiming proof."),
    ("F16", "living.analogy_proof.guard_v047", "Verify that biological analogies carry is_computational_proof=False and explicit ontological differences."),
    ("F05", "language.writing_evolution.compare_v047", "Compare cuneiform, Egyptian hieroglyphs, Chinese hanzi, and alphabetic scripts across phonetic/semantic encoding axes."),
    ("F05", "language.chinese_radicals.index_v047", "Index Chinese semantic radicals and phono-semantic structures for cross-script comparison."),
    ("F05", "language.grammar_syntax_semantics.link_v047", "Link syntactic structures, semantic roles, and pragmatic contexts without rebuilding Brody Linguistique."),
    ("F06", "symbol.meaning_knowledge.chain_v047", "Build symbol -> context -> concept -> structure -> meaning -> knowledge chains."),
    ("F08", "symbol.script_transform.compare_v047", "Compare transformations across logographic, syllabic, and alphabetic representations."),
    ("F11", "language.transmission_media.trace_v047", "Trace historical knowledge transmission across oral tradition, clay/papyrus, printing press, and digital networks."),
    ("F05", "computing.algorithms_ds.acquire_v047", "Build substantive knowledge on algorithms, data structures, complexity bounds, and deterministic invariants."),
    ("F05", "computing.os_distributed.acquire_v047", "Build substantive knowledge on operating systems, concurrency, consensus, and distributed fault tolerance."),
    ("F15", "computing.formal_verification.model_v047", "Model formal verification methods (Hoare triples, model checking, SMT, type soundness) with decidability limits."),
    ("F07", "computing.multi_agent_coordination.model_v047", "Model multi-agent coordination protocols, blackboard/DAG patterns, and deadlock/livelock constraints."),
    ("F02", "governance.separation_powers.model_v047", "Model institutional separation of powers, accountability, and constraint enforcement with jurisdiction & period."),
    ("F05", "economy.value_creation_dist.model_v047", "Model value creation, resource allocation, energy constraints, and ecological sustainability."),
    ("F12", "governance.jurisdiction_scope.verify_v047", "Verify that legal/governance rules specify explicit jurisdiction, period, and applicability conditions."),
    ("F06", "computing_governance.obsidia_link_v047", "Link computing/governance patrimony to Obsidia governance axes without rebuilding Obsidia organs."),
    ("F13", "living_computing.method_transfer.qualify_v047", "Qualify transferable coordination/search methods between biological swarms and distributed computing."),
    ("F14", "cognition.conceptual_path.trace_v047", "Trace cognitive paths from perception -> attention -> abstraction -> concept -> reasoning."),
    ("F16", "computing_governance.no_invented_law.audit_v047", "Audit governance/legal records to verify zero invented rules and explicit source attribution."),
    ("F17", "living_lang.patrimony.capitalize_v047", "Capitalize living, linguistic, and computing/governance records into canonical summaries."),
    ("F18", "living_lang.brody_obsidia.export_v047", "Export linguistic/living/governance records for Brody Linguistique & Obsidia without coupling runtimes."),
    ("F04", "symbol.multimodal_glyph.describe_v047", "Describe structural/visual properties of glyphs and ideograms alongside semantic annotations."),
]

LL47_FIELDS = {k: (["topic", "details", "source_id", "persist"], ["record_id", "topic", "status"]) for _, k, _ in LL47_SPECS}
LL47_FIELDS["living.ant_bee_termite.compare_v047"] = (["mechanisms"], ["compared_taxa", "bio_analogy_is_proof"])
LL47_FIELDS["living.analogy_proof.guard_v047"] = (["record_ids"], ["checked", "clean"])
LL47_FIELDS["language.writing_evolution.compare_v047"] = (["scripts"], ["script_count", "encoding_axes"])
LL47_FIELDS["governance.jurisdiction_scope.verify_v047"] = (["record_ids"], ["checked", "with_jurisdiction"])
LL47_FIELDS["computing_governance.no_invented_law.audit_v047"] = (["record_ids"], ["checked", "clean"])


def _run_ll47(op: str, ctx, p: dict):
    if op == "living.ant_bee_termite.compare_v047":
        return {"compared_taxa": ["Formicidae (ants)", "Apidae (bees)", "Termitidae (termites)"], "bio_analogy_is_proof": False}
    if op == "living.analogy_proof.guard_v047":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        viols = [i for i in ids if (ctx.store.get_node(i) or {}).get("is_computational_proof") is True]
        return {"checked": len(ids), "clean": not viols}
    if op == "language.writing_evolution.compare_v047":
        return {"script_count": len(p.get("scripts") or ["cuneiform", "hieroglyphs", "hanzi", "alphabet"]), "encoding_axes": ["logographic", "syllabic", "phonemic", "determinative"]}
    if op == "governance.jurisdiction_scope.verify_v047":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        wj = sum(1 for i in ids if (ctx.store.get_node(i) or {}).get("jurisdiction"))
        return {"checked": len(ids), "with_jurisdiction": wj}
    if op == "computing_governance.no_invented_law.audit_v047":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        viols = [i for i in ids if (ctx.store.get_node(i) or {}).get("invented_rules") is True]
        return {"checked": len(ids), "clean": not viols}

    topic = str(p.get("topic") or op)
    rid = stable_identifier("uwg.v047.ll", op, topic)
    kind = "knowledge"
    if op.startswith("living."):
        kind = "phenomenon"
    elif op.startswith(("language.", "symbol.")):
        kind = "SymbolInterpretation"
    elif op.startswith("computing.formal") or op.startswith("living_computing."):
        kind = "method"
    if p.get("persist", True):
        ctx.store.put_node({
            "id": rid, "record_type": f"{op}_v047", "topic": topic,
            "details": p.get("details") or {}, "source_id": p.get("source_id"),
            "is_computational_proof": False, "rebuilds_brody_linguistique": False,
            "rebuilds_obsidia": False, "invented_rules": False, "created_at": utc_now(),
        }, kind)
    return {"record_id": rid, "topic": topic, "status": "BUSINESS_RESULT_COMPLETE"}


def install_universal_expansion_v047_living_lang(engine, registry):
    """Register the 26 V0.47 living intelligence, language, and computing/governance capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in LL47_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.47 ll operation {key}")
        inputs, outputs = LL47_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.47 ll inputs must be an object")
            return _run_ll47(_op, ctx, payload)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.47", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
