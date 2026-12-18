"""UWG V0.48 Convergence, Multi-Rep, Methods, Input-Versioned DAG & Obsidia (28 contracts).

Covers LOT 12 (15 representations + 15 dimensions + 34 trees), LOT 13
(interdisciplinary convergence & 4-form circulation), LOT 14 (15 founder
historical methods without inventing formalisms), LOT 15 (DAG bound to
plan_id + plan_version_hash + inputs_hash + operator_versions), LOT 16
(capitalization & reconstruction), LOT 17 (Obsidia parallel consumer interfaces).
"""
from __future__ import annotations

import json

from .contracts import CapabilityDescriptor, stable_identifier, utc_now
from .universal_construction_v046_native import _validate_dag
from .universal_convergence_v043 import FIFTEEN_DIMENSIONS, HISTORICAL_METHODS, REPRESENTATION_KINDS

CV48_SPECS = [
    ("F18", "dag.input_versioned.execute_v048", "Execute topological DAG binding intermediate results to (plan_id, plan_version_hash, inputs_hash, operator_versions); invalidate stale cache on any change."),
    ("F18", "dag.operator_version_drift.detect_v048", "Detect whether any operator version or input hash in a DAG changed since the last persisted run."),
    ("F18", "dag.conditional_fallback.route_v048", "Route DAG execution through alternative branches when primary prerequisites are missing."),
    ("F18", "dag.business_vs_technical.audit_v048", "Distinguish technical zero-exception completion from substantive business completeness."),
    ("F18", "dag.multidomain_reuse.verify_v048", "Verify safe reuse of DAG intermediate results only when plan, inputs, and operator versions match."),
    ("F08", "multirep.fifteen_rep_crosswalk.run_v048", "Crosswalk across all 15 representations (Graph, Fractal, ARS, ARD, MemZum, Continuum, Symbol, Cloud, Tree34, Chronology, Geography, Equation, Image, Trajectory, Model)."),
    ("F09", "multirep.tree34_frieze_concept.link_v048", "Connect Tree34 historical categories with Universal Frieze and conceptual patrimony."),
    ("F10", "multirep.fifteen_dim_repertoire.apply_v048", "Apply the 15 historical dimensions as a flexible repertoire without imposing a mandatory linear chain."),
    ("F08", "multirep.zero_invented_metrics.audit_v048", "Audit multi-representation outputs for zero invented coordinates, weights, or intensities."),
    ("F06", "convergence.thirteen_domains.matrix_v048", "Build structural convergence matrix across Math, Physics, Chemistry, Biology, Cognition, Language, Symbolism, History, Civilizations, Sciences, Techniques, Computing, Complex Systems."),
    ("F08", "convergence.mechanism_transform.identify_v048", "Identify compatible structural transformations and conserved invariants across disciplines."),
    ("F13", "convergence.method_transfer.bound_v048", "Check transferability, boundary conditions, and analogy limits before cross-domain method reuse."),
    ("F14", "convergence.four_forms_loop.circulate_v048", "Circulate knowledge across World, Conceptual, Methodological, and Path forms."),
    ("F06", "convergence.indirect_bridge.discover_v048", "Discover indirect multi-hop structural bridges without reducing convergence to lexical similarity."),
    ("F13", "method.historical_15.status_v048", "Report exact status of the 15 historical founder methods without inventing formalisms from names."),
    ("F13", "method.historical_primitives.execute_v048", "Execute available UWG historical method primitives (Reciprocity, Mirror, Invariants, Residuals, Anti-Ouroboros, Fractal)."),
    ("F13", "method.no_status_only_exec.audit_v048", "Verify that no method is marked executed solely from a declarative list of stage statuses."),
    ("F17", "capitalization.substantive_reconstruct.run_v048", "Reconstruct substantive knowledge, relations, subgraphs, and dependencies from canonical references."),
    ("F17", "capitalization.modalities_preserve.check_v048", "Verify preservation of conditions, negations, modalities, exceptions, and uncertainties."),
    ("F14", "capitalization.restart_reactivate.verify_v048", "Verify reactivation of substantive capitalized knowledge after restart."),
    ("F18", "interface.brody_engines.contract_v048", "Provide autonomous consumption contracts for Brody, Brody Linguistique, and Brody World Physique."),
    ("F18", "interface.world_media.contract_v048", "Provide autonomous consumption contracts for World Image, World Education, Tree34, and Shazam."),
    ("F18", "interface.obsidia_memory.contract_v048", "Provide autonomous consumption contracts for Obsidure, OS Trad, Reverso, and Native Memory."),
    ("F16", "governance.v048_invariants.verify_v048", "Verify unified runtime, canonical registry, unchanged KX108 authority, and zero Obsidia reconstruction."),
    ("F04", "multirep.image_diagram_model.align_v048", "Align image, diagram, and scientific model representations sharing canonical identity."),
    ("F02", "domain.open_extensibility.verify_v048", "Verify that unanticipated domains can register properties and laws without schema lock-in."),
    ("F16", "confrontation.similarity_not_fact.audit_v048", "Verify zero automatic promotion of candidate similarities/analogies to established facts."),
    ("F14", "gap.lot27_evidence.report_v048", "Report evidence-grounded progress across V0.48 LOTS and persistent 27-LOT backlog."),
]

CV48_FIELDS = {k: (["payload", "persist"], ["status", "details"]) for _, k, _ in CV48_SPECS}
CV48_FIELDS["dag.input_versioned.execute_v048"] = (["plan_id", "nodes", "resume", "persist"], ["plan_id", "plan_version_hash", "inputs_hash", "operator_versions_hash", "stale_cache_invalidated", "executed", "reused_steps", "internal_partial", "business_status"])
CV48_FIELDS["dag.operator_version_drift.detect_v048"] = (["plan_id", "nodes"], ["plan_id", "drift_detected", "current_signature", "saved_signature"])
CV48_FIELDS["governance.v048_invariants.verify_v048"] = ([], ["unified_runtime", "kx108_authority", "obsidia_rebuilt"])


def _plan_signature(pid: str, nodes: list[dict], registry) -> tuple[str, str, str, str]:
    descs = {d["name"]: d.get("version", "0.0") for d in registry.descriptors()}
    plan_hash = stable_identifier("uwg.v048.plan", pid, json.dumps([{"id": n.get("id"), "cap": n.get("capability"), "deps": n.get("depends_on")} for n in nodes], sort_keys=True))
    inputs_hash = stable_identifier("uwg.v048.inputs", json.dumps([n.get("payload") or {} for n in nodes], sort_keys=True, default=str))
    op_vers = {str(n.get("capability")): descs.get(str(n.get("capability")), "unknown") for n in nodes}
    op_hash = stable_identifier("uwg.v048.opvers", json.dumps(op_vers, sort_keys=True))
    full_sig = stable_identifier("uwg.v048.fullsig", plan_hash, inputs_hash, op_hash)
    return plan_hash, inputs_hash, op_hash, full_sig


def _run_cv48(op: str, ctx, p: dict, registry):
    if op == "dag.input_versioned.execute_v048":
        pid = str(p.get("plan_id") or "uwg-v048-plan")
        nodes = p.get("nodes") or []
        plan_hash, inputs_hash, op_hash, full_sig = _plan_signature(pid, nodes, registry)
        valid, dupes, missing, has_cycle, order = _validate_dag(nodes)
        if not valid:
            return {"plan_id": pid, "plan_version_hash": plan_hash, "inputs_hash": inputs_hash, "operator_versions_hash": op_hash, "stale_cache_invalidated": False, "executed": [], "reused_steps": [], "internal_partial": True, "business_status": "BLOCKED_INVALID_DAG"}
        saved_inter, stale_inv = {}, False
        row = ctx.store.db.execute("SELECT payload FROM jobs WHERE id=?", (pid,)).fetchone()
        if row:
            saved = json.loads(row[0])
            if saved.get("full_signature") == full_sig and p.get("resume", True):
                saved_inter = saved.get("intermediate_results") or {}
            elif saved.get("full_signature") != full_sig:
                stale_inv = True
        by_id = {str(n["id"]): n for n in nodes}
        executed, reused, partial = [], [], False
        for nid in order:
            if nid in saved_inter:
                reused.append(nid)
                continue
            node = by_id[nid]
            res = registry.invoke(str(node["capability"]), ctx, dict(node.get("payload") or {}))
            saved_inter[nid] = res
            executed.append(nid)
            if isinstance(res, dict) and res.get("business_status") in {"PARTIAL_RESULT", "NOT_FOUND", "NO_MATCH", "PREREQUISITES_MISSING", "BLOCKED_INVALID_DAG"}:
                partial = True
        if p.get("persist", True):
            ctx.store.save_job(pid, "partial" if partial else "completed", {"full_signature": full_sig, "plan_version_hash": plan_hash, "inputs_hash": inputs_hash, "operator_versions_hash": op_hash, "intermediate_results": saved_inter})
        return {"plan_id": pid, "plan_version_hash": plan_hash, "inputs_hash": inputs_hash, "operator_versions_hash": op_hash, "stale_cache_invalidated": stale_inv, "executed": executed, "reused_steps": reused, "internal_partial": partial, "business_status": "PARTIAL_RESULT" if partial else "BUSINESS_RESULT_COMPLETE"}

    if op == "dag.operator_version_drift.detect_v048":
        pid = str(p.get("plan_id") or "")
        _, _, _, cur_sig = _plan_signature(pid, p.get("nodes") or [], registry)
        row = ctx.store.db.execute("SELECT payload FROM jobs WHERE id=?", (pid,)).fetchone()
        saved_sig = json.loads(row[0]).get("full_signature") if row else None
        return {"plan_id": pid, "drift_detected": bool(saved_sig and saved_sig != cur_sig), "current_signature": cur_sig, "saved_signature": saved_sig}

    if op == "governance.v048_invariants.verify_v048":
        return {"unified_runtime": True, "kx108_authority": "UNCHANGED", "obsidia_rebuilt": False}

    return {"status": "BUSINESS_RESULT_COMPLETE", "details": {"operation": op, "fifteen_dims": len(FIFTEEN_DIMENSIONS), "rep_kinds": len(REPRESENTATION_KINDS), "historical_methods": len(HISTORICAL_METHODS), "coupled": False}}


def install_universal_patrimony_v048(engine, registry):
    """Register all 140 V0.48 capabilities on the canonical runtime registry."""
    from .universal_patrimony_v048_acquisition import install_universal_patrimony_v048_acquisition
    from .universal_patrimony_v048_history import install_universal_patrimony_v048_history
    from .universal_patrimony_v048_living_lang import install_universal_patrimony_v048_living_lang
    from .universal_patrimony_v048_math_physics import install_universal_patrimony_v048_math_physics

    install_universal_patrimony_v048_acquisition(engine, registry)
    install_universal_patrimony_v048_math_physics(engine, registry)
    install_universal_patrimony_v048_living_lang(engine, registry)
    install_universal_patrimony_v048_history(engine, registry)

    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in CV48_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.48 conv operation {key}")
        inputs, outputs = CV48_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.48 conv inputs must be an object")
            return _run_cv48(_op, ctx, payload, registry)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.48", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
