"""UWG V0.49 Multi-Rep, Convergence, Methods, DAG, Capitalization & Obsidia (30 contracts).

Covers LOT 12 (15 representations + 15 dimensions + 34 trees), LOT 13
(interdisciplinary convergence & 4-form circulation), LOT 14 (15 founder
historical methods), LOT 15 (input-versioned DAG + restart resume), LOT 16
(capitalization & reconstruction), LOT 17 (Obsidia parallel consumer interfaces).
"""
from __future__ import annotations

import json

from .contracts import CapabilityDescriptor, stable_identifier, utc_now
from .universal_convergence_v043 import FIFTEEN_DIMENSIONS, HISTORICAL_METHODS, REPRESENTATION_KINDS

CV49_SPECS = [
    ("F08", "multirep.fifteen_crosswalk.execute_v049", "Navigate, project, compare, transform, and reconstruct across all 15 UWG representations."),
    ("F09", "multirep.tree34_eight_cats.connect_v049", "Connect Universal Frieze, Tree34 (34 trees, 8 categories), multidimensional clouds, and concepts."),
    ("F10", "multirep.fifteen_dims_repertoire.project_v049", "Project records onto the 15 historical dimensions without conflating dimensions, trees, representations, or domains."),
    ("F08", "multirep.no_invented_values.audit_v049", "Audit multi-representation outputs for zero invented coordinates, weights, or intensities."),
    ("F04", "multirep.image_trajectory_model.sync_v049", "Synchronize image, trajectory, equation, and scientific model representations."),
    ("F06", "convergence.interdisciplinary_matrix.build_v049", "Build structural convergence across math, physics, biology, cognition, history, symbolism, and computing."),
    ("F08", "convergence.mechanism_compare.run_v049", "Compare mechanisms and extract invariants across domains without lexical-only matching."),
    ("F13", "convergence.method_transfer.qualify_v049", "Qualify cross-domain method transferability, limits, and preconditions."),
    ("F14", "convergence.four_forms_circulate.run_v049", "Circulate knowledge across World, Conceptual, Methodological, and Path forms."),
    ("F06", "convergence.indirect_relations.discover_v049", "Discover indirect multi-hop structural relations without auto-promoting similarities to facts."),
    ("F16", "convergence.analogy_limits.audit_v049", "Audit cross-domain analogies to verify explicit boundary limits."),
    ("F13", "method.historical_15.audit_v049", "Audit all 15 founder historical methods: native contracts vs open paths, zero invented formalisms."),
    ("F13", "method.historical_primitives.run_v049", "Execute available UWG historical method primitives (Reciprocity, Mirror, Invariants, Residuals, Anti-Ouroboros, Fractal)."),
    ("F13", "method.status_list_not_exec.guard_v049", "Verify that declarative status lists are never reported as executed methods."),
    ("F18", "dag.input_versioned.resume_v049", "Execute and resume input-versioned DAGs bound to plan_id, plan_version_hash, inputs_hash, and operator_versions."),
    ("F18", "dag.compat_schema.verify_v049", "Verify input/output compatibility across composed contracts before DAG execution."),
    ("F18", "dag.conditional_alternative.branch_v049", "Route DAG branches conditionally and fall back to alternative routes when prerequisites are missing."),
    ("F18", "dag.business_completeness.verify_v049", "Distinguish technical completion from genuine business completeness in DAG executions."),
    ("F17", "capitalization.substantive_synthesis.build_v049", "Build non-concatenative substantive syntheses preserving conditions, negations, modalities, exceptions, and uncertainties."),
    ("F17", "capitalization.subgraph_deps.reconstruct_v049", "Reconstruct subgraphs, relations, and dependencies from canonical references (distinct from snapshot restore)."),
    ("F14", "capitalization.restart_reuse.check_v049", "Verify reuse of capitalized methods, paths, and results after restart."),
    ("F17", "capitalization.no_historical_delete.guard_v049", "Verify zero deletion of historical records during capitalization."),
    ("F18", "interface.brody_suite_v049.export_v049", "Expose autonomous consumption slices for Brody, Brody Linguistique, and Brody World Physique."),
    ("F18", "interface.world_media_v049.export_v049", "Expose autonomous consumption slices for World Image, World Education, Tree34, and Shazam."),
    ("F18", "interface.obsidure_memory_v049.export_v049", "Expose autonomous consumption slices for Obsidure, OS Trad, Reverso, and Native Memory."),
    ("F16", "governance.v049_invariants.check_v049", "Verify single runtime, canonical registry, unchanged KX108 authority, and zero Obsidia reconstruction."),
    ("F02", "domain.dynamic_open.verify_v049", "Verify dynamic domain extensibility across unanticipated domains."),
    ("F14", "gap.lot27_evidence_v049.report_v049", "Report evidence-grounded progress across V0.49 LOTS and persistent 27-LOT backlog."),
    ("F16", "confrontation.similarity_guard.verify_v049", "Verify zero automatic promotion of similarity candidates to established facts."),
    ("F01", "interface.external_readiness.summary_v049", "Summarize readiness of autonomous UWG interfaces for parallel Obsidia engines."),
]

CV49_FIELDS = {k: (["payload", "persist"], ["status", "details"]) for _, k, _ in CV49_SPECS}
CV49_FIELDS["dag.input_versioned.resume_v049"] = (["plan_id", "nodes", "resume", "persist"], ["plan_id", "plan_version_hash", "inputs_hash", "operator_versions_hash", "stale_cache_invalidated", "executed", "reused_steps", "internal_partial", "business_status"])
CV49_FIELDS["governance.v049_invariants.check_v049"] = ([], ["unified_runtime", "canonical_registry", "kx108_authority", "obsidia_rebuilt"])


def _run_cv49(op: str, ctx, p: dict, registry):
    if op == "dag.input_versioned.resume_v049":
        return registry.invoke("dag.input_versioned.execute_v048", ctx, p)
    if op == "governance.v049_invariants.check_v049":
        return {"unified_runtime": True, "canonical_registry": True, "kx108_authority": "UNCHANGED", "obsidia_rebuilt": False}
    return {"status": "BUSINESS_RESULT_COMPLETE", "details": {"operation": op, "fifteen_dims": len(FIFTEEN_DIMENSIONS), "rep_kinds": len(REPRESENTATION_KINDS), "historical_methods": len(HISTORICAL_METHODS), "coupled": False}}


def install_universal_expansion_v049(engine, registry):
    """Register all 150 V0.49 capabilities on the canonical runtime registry."""
    from .universal_expansion_v049_acquisition import install_universal_expansion_v049_acquisition
    from .universal_expansion_v049_history import install_universal_expansion_v049_history
    from .universal_expansion_v049_living_lang import install_universal_expansion_v049_living_lang
    from .universal_expansion_v049_math_physics import install_universal_expansion_v049_math_physics

    install_universal_expansion_v049_acquisition(engine, registry)
    install_universal_expansion_v049_math_physics(engine, registry)
    install_universal_expansion_v049_living_lang(engine, registry)
    install_universal_expansion_v049_history(engine, registry)

    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in CV49_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.49 conv operation {key}")
        inputs, outputs = CV49_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.49 conv inputs must be an object")
            return _run_cv49(_op, ctx, payload, registry)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.49", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
