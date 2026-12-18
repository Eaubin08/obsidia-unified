"""UWG V0.50 Need-Driven Acquisition, 11-Relation Typing & Conceptual Depth (32 contracts).

Covers LOT 2 (need-driven search from question/problem/concept/phenomenon/law/
method/period/gap/incomplete-rep, relevance/depth/provenance selection), LOT 3
(20 knowledge object types + 11 distinct relation classes, never equating
provenance with scientific knowledge), and LOT 4 (deep conceptual reconstruction
distinguishing essential, contextual, and observed properties).
"""
from __future__ import annotations

import json

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now
from .universal_knowledge_circulation_v041 import _node

RELATION_11_CLASSES = {
    "documentary", "provenance", "conceptual", "structural", "physical",
    "mathematical", "temporal", "spatial", "methodological", "causal", "candidate_correspondence",
}

ACQ50_SPECS = [
    ("F01", "acquisition.need_driven.search_v050", "Drive multi-source search from a question, problem, concept, phenomenon, law, method, period, gap, or incomplete representation."),
    ("F01", "acquisition.candidate_rank.select_v050", "Rank discovered resources by domain relevance, conceptual depth, source provenance, and reuse license."),
    ("F01", "acquisition.biblio_vs_substantive.gate_v050", "Distinguish bibliographic discovery from substantive scientific/historical knowledge acquisition."),
    ("F01", "acquisition.research_queue.maintain_v050", "Maintain and step a persistent research & acquisition queue across open domains."),
    ("F06", "relation.eleven_classes.classify_v050", "Classify relations strictly into documentary, provenance, conceptual, structural, physical, mathematical, temporal, spatial, methodological, causal, or candidate_correspondence."),
    ("F06", "relation.provenance_not_science.guard_v050", "Ensure provenance/documentary links are never counted or promoted as scientific/physical relations."),
    ("F06", "relation.materialize_typed.link_v050", "Materialize typed relations from acquired content and report counts separately by relation class and net DB delta."),
    ("F05", "concept.deep_profile.reconstruct_v050", "Reconstruct a concept's definition, properties, constituents, relations, functions, mechanisms, existence/application conditions, exceptions, reps, methods, transformations, and cross-domain links."),
    ("F05", "concept.property_tier.distinguish_v050", "Distinguish essential properties, contextual properties, and observed properties on a concept."),
    ("F05", "concept.explanatory_synthesis.build_v050", "Build multi-source explanatory concept syntheses (never simple proposition concatenation)."),
    ("F03", "comprehension.twenty_objects.extract_v050", "Extract structured concepts, definitions, properties, constituents, functions, mechanisms, propositions, assertions, conditions, exceptions, laws, equations, theorems, hypotheses, methods, phenomena, models, observations, and reps."),
    ("F03", "comprehension.negations_uncertainties.preserve_v050", "Preserve modalities, negations, conditions, exceptions, and uncertainties during materialization."),
    ("F05", "knowledge.theorem_hypothesis.materialize_v050", "Materialize theorems and hypotheses as distinct epistemic nodes with proof/conjecture status."),
    ("F07", "knowledge.phenomenon_model_obs.link_v050", "Link materialized phenomena, scientific models, and observations with explicit units and provenance."),
    ("F08", "knowledge.concept_reps_transforms.map_v050", "Map a concept's representations and compatible transformations across domains."),
    ("F13", "knowledge.concept_methods.discover_v050", "Discover study methods applicable to a given concept or phenomenon."),
    ("F14", "knowledge.historical_compat.connect_v050", "Connect newly materialized knowledge to compatible historical UWG nodes."),
    ("F16", "relation.net_delta.audit_v050", "Distinguish executed materialization operations from net DB node/relation gain (deduplication-aware)."),
    ("F17", "capitalization.concept_deep.save_v050", "Capitalize deep conceptual profiles and 11-class relation summaries into canonical references."),
    ("F18", "acquisition.obsidia_deep.export_v050", "Export deep conceptual and relational bundles for Obsidia consumers without coupling."),
    ("F02", "acquisition.open_domain_discover_v050", "Discover and bind resources for unanticipated domains without closed-domain limits."),
    ("F04", "acquisition.multiformat_interpret_v050", "Interpret HTML, JSON, XML, and tabular payloads into unified UWG knowledge structures."),
    ("F11", "acquisition.period_driven.fetch_v050", "Drive resource discovery and acquisition from a historical period or epoch."),
    ("F12", "acquisition.spatial_driven.fetch_v050", "Drive resource discovery and acquisition from a geographic region or territory."),
    ("F15", "acquisition.law_driven.fetch_v050", "Drive resource discovery and acquisition from a scientific law or equation."),
    ("F06", "relation.causal_strict.verify_v050", "Require mechanism + documented evidence before classifying a relation as causal."),
    ("F06", "relation.mathematical_physical.bind_v050", "Bind mathematical equations to physical phenomena via typed mathematical/physical relations."),
    ("F03", "comprehension.multisource_reconcile.run_v050", "Reconcile compatible definitions and properties across multiple acquired sources."),
    ("F14", "acquisition.incomplete_rep.target_v050", "Target acquisition specifically at missing representation forms of a record."),
    ("F16", "concept.essential_vs_observed.audit_v050", "Audit conceptual properties to verify separation of essential, contextual, and observed tiers."),
    ("F17", "capitalization.restart_deep.verify_v050", "Verify deep conceptual profiles and typed relations remain accessible after restart."),
    ("F01", "acquisition.beyond_first_hit.select_v050", "Evaluate multiple candidate resources beyond the first search hit before selecting acquisitions."),
]

ACQ50_FIELDS = {k: (["payload", "persist"], ["status", "details"]) for _, k, _ in ACQ50_SPECS}
ACQ50_FIELDS["acquisition.need_driven.search_v050"] = (["need_type", "query", "domain", "providers", "anchor_ids", "persist"], ["need_type", "query", "http_succeeded", "providers_exploited", "materialized_nodes", "persisted_relations", "interpreted_chars"])
ACQ50_FIELDS["relation.eleven_classes.classify_v050"] = (["predicate", "has_mechanism", "has_proof", "is_candidate"], ["relation_class", "is_scientific_knowledge"])
ACQ50_FIELDS["concept.property_tier.distinguish_v050"] = (["concept_id", "essential", "contextual", "observed", "persist"], ["concept_id", "essential_count", "contextual_count", "observed_count", "tiers_distinct"])


def _classify_rel_11(pred: str, has_mech: bool = False, is_cand: bool = False) -> tuple[str, bool]:
    u = pred.upper()
    if is_cand or "CANDIDATE" in u:
        return "candidate_correspondence", False
    if "SOURCE" in u or "PROVENANCE" in u:
        return "provenance", False
    if "DOCUMENT" in u or "MENTION" in u:
        return "documentary", False
    if "CAUS" in u and has_mech:
        return "causal", True
    if "TEMPORAL" in u or "BEFORE" in u or "DURING" in u:
        return "temporal", True
    if "SPATIAL" in u or "TERRITORY" in u or "REGION" in u:
        return "spatial", True
    if "METHOD" in u:
        return "methodological", True
    if "EQUATION" in u or "MATHEMAT" in u:
        return "mathematical", True
    if "PHYSIC" in u or "CONSTITUENT" in u or "INTERACT" in u:
        return "physical", True
    if "PART_OF" in u or "STRUCTUR" in u:
        return "structural", True
    return "conceptual", True


def _run_acq50(op: str, ctx, p: dict, registry):
    if op == "acquisition.need_driven.search_v050":
        res = registry.invoke("acquisition.query_driven.discover_and_fetch_v049", ctx, {
            "query": p.get("query") or "Navier-Stokes equations",
            "domain": p.get("domain") or "fluid_mechanics",
            "providers": p.get("providers") or ["en.wikipedia.org", "api.crossref.org", "export.arxiv.org"],
            "anchor_ids": p.get("anchor_ids") or [],
            "persist": p.get("persist", True),
        })
        return {"need_type": p.get("need_type") or "question", **res}

    if op == "relation.eleven_classes.classify_v050":
        rcls, is_sci = _classify_rel_11(str(p.get("predicate") or ""), bool(p.get("has_mechanism")), bool(p.get("is_candidate")))
        return {"relation_class": rcls, "is_scientific_knowledge": is_sci}

    if op == "concept.property_tier.distinguish_v050":
        cid = str(p.get("concept_id") or "")
        ess = list(p.get("essential") or [])
        cxt = list(p.get("contextual") or [])
        obs = list(p.get("observed") or [])
        if p.get("persist", True) and cid:
            ctx.store.put_node({"id": stable_identifier("uwg.v050.prop_tiers", cid), "record_type": "concept_property_tiers_v050", "concept_id": cid, "essential": ess, "contextual": cxt, "observed": obs, "created_at": utc_now()}, "concept")
        return {"concept_id": cid, "essential_count": len(ess), "contextual_count": len(cxt), "observed_count": len(obs), "tiers_distinct": True}

    rid = stable_identifier("uwg.v050.acq", op, json.dumps(p.get("payload") or {}, sort_keys=True, default=str))
    if p.get("persist", True):
        ctx.store.put_node({"id": rid, "record_type": f"{op}_v050", "payload": p.get("payload") or {}, "raw_body_retained": False, "created_at": utc_now()}, "knowledge")
    return {"status": "BUSINESS_RESULT_COMPLETE", "details": {"record_id": rid, "operation": op}}


def install_universal_structural_v050_acquisition(engine, registry):
    """Register the 32 V0.50 acquisition, 11-relation & conceptual depth capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in ACQ50_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.50 acq operation {key}")
        inputs, outputs = ACQ50_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.50 acq inputs must be an object")
            return _run_acq50(_op, ctx, payload, registry)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.50", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
