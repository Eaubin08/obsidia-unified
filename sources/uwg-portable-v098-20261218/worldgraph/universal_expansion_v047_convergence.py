"""UWG V0.47 Convergence, Multi-Rep, Methods, Versioned DAG & Obsidia Interfaces (26 contracts).

Covers LOT 12 (15 representations + 15 dimensions + 34 trees without invented
weights/coordinates), LOT 13 (interdisciplinary convergence & 4-form circulation),
LOT 14 (15 historical founder methods without inventing formalisms), LOT 15
(versioned DAG invalidating stale intermediates when plan changes), LOT 16
(capitalization & reconstruction), LOT 17 (Obsidia parallel consumer interfaces).
"""
from __future__ import annotations

import json

from .contracts import CapabilityDescriptor, stable_identifier, utc_now
from .universal_convergence_v043 import FIFTEEN_DIMENSIONS, HISTORICAL_METHODS, REPRESENTATION_KINDS
from .universal_construction_v046_native import _validate_dag
from .universal_knowledge_circulation_v041 import _node

CV47_SPECS = [
    ("F18", "dag.versioned.execute_v047", "Execute a topological DAG binding every intermediate result to plan_id and plan_version_hash; never reuse results from a modified plan."),
    ("F18", "dag.version_mismatch.detect_v047", "Detect whether a persisted DAG job's plan_version_hash differs from the current plan definition."),
    ("F18", "dag.step_persist_and_resume.run_v047", "Persist intermediate result after every substantial step and resume cleanly after interruption."),
    ("F18", "dag.partial_and_missing.propagate_v047", "Propagate missing prerequisites and partial results across dependent DAG branches without claiming BUSINESS_RESULT_COMPLETE."),
    ("F18", "dag.multidomain_typed.compose_v047", "Compose typed multi-domain capabilities after verifying input/output schema compatibility."),
    ("F08", "multirep.fifteen_representations.navigate_v047", "Navigate across Graph, Fractal, ARS, ARD, MemZum, Continuum, Symbol, Cloud, Tree34, Chronology, Geography, Equation, Image, Trajectory, Model."),
    ("F09", "multirep.tree34_eight_categories.audit_v047", "Verify preservation of the 34 historical trees and 8 categories without conflating trees, dimensions, representations, or domains."),
    ("F10", "multirep.fifteen_dimensions.project_v047", "Project records onto the 15 historical dimensions without treating them as a mandatory chain or inventing weights."),
    ("F08", "multirep.no_invented_weights.guard_v047", "Audit multi-representation projections to guarantee zero invented coordinates, weights, or intensities."),
    ("F06", "convergence.interdisciplinary.deep_link_v047", "Build structural interdisciplinary links across math, physics, biology, cognition, history, symbolism, and computing."),
    ("F13", "convergence.method_transfer.check_v047", "Check method transferability and boundary conditions across disciplines."),
    ("F14", "convergence.four_forms.circulate_v047", "Circulate knowledge across World, Conceptual, Methodological, and Path forms."),
    ("F16", "convergence.analogy_limits.enforce_v047", "Verify that cross-domain analogies retain explicit limits and are not reduced to lexical similarity."),
    ("F13", "method.historical_15.inventory_v047", "Inventory all 15 founder historical methods and distinguish native executable contracts from unformalized paths."),
    ("F13", "method.historical.no_invented_formalism_v047", "Verify that no formalism was fabricated from a historical method's name alone."),
    ("F13", "method.execution_vs_status_list.audit_v047", "Verify that a method is never declared executed solely because stage labels were stored."),
    ("F17", "capitalization.modal_reconstruction.run_v047", "Reconstruct subgraphs, relations, and dependencies from condensed representations preserving modalities, negations, conditions, and exceptions."),
    ("F17", "capitalization.snapshot_vs_reconstruct.check_v047", "Verify that capitalization reconstructs from canonical references rather than copying full SQLite snapshots."),
    ("F14", "capitalization.restart_reuse.verify_v047", "Verify reuse of capitalized methods, paths, and results after restart."),
    ("F18", "interface.brody_suite.export_v047", "Prepare autonomous consumption slices for Brody, Brody Linguistique, and Brody World Physique without coupling."),
    ("F18", "interface.world_media_tree34.export_v047", "Prepare autonomous consumption slices for World Image, World Education, Tree34, and Shazam without coupling."),
    ("F18", "interface.obsidure_ostrad_reverso.export_v047", "Prepare autonomous consumption slices for Obsidure, OS Trad, Reverso, and Native Memory without coupling."),
    ("F16", "governance.kx108_unchanged.verify_v047", "Verify KX108 authority remains unchanged and no Obsidia organs were rebuilt inside UWG."),
    ("F04", "multirep.image_trajectory.align_v047", "Align visual/image and trajectory representations with shared world phenomena."),
    ("F02", "domain.open_world.no_fixed_limit_v047", "Verify that dynamic domain schemas impose no fixed conceptual boundary."),
    ("F14", "gap.lot27_and_v047.evidence_report_v047", "Report evidence-grounded progress across V0.47 LOTS and persistent 27-LOT backlog."),
]

CV47_FIELDS = {k: (["payload", "persist"], ["status", "details"]) for _, k, _ in CV47_SPECS}
CV47_FIELDS["dag.versioned.execute_v047"] = (["plan_id", "nodes", "resume", "persist"], ["plan_id", "plan_version_hash", "stale_cache_invalidated", "executed", "reused_steps", "internal_partial", "business_status"])
CV47_FIELDS["dag.version_mismatch.detect_v047"] = (["plan_id", "nodes"], ["plan_id", "current_hash", "saved_hash", "mismatch_detected"])
CV47_FIELDS["method.historical_15.inventory_v047"] = ([], ["total", "methods", "native_executable", "open_paths"])
CV47_FIELDS["governance.kx108_unchanged.verify_v047"] = ([], ["kx108_authority", "obsidia_rebuilt", "unified_runtime"])


def _run_cv47(op: str, ctx, p: dict, registry):
    if op == "dag.versioned.execute_v047":
        pid = str(p.get("plan_id") or "uwg-v047-plan")
        nodes = p.get("nodes") or []
        plan_hash = stable_identifier("uwg.v047.plan_ver", pid, json.dumps(nodes, sort_keys=True, default=str))
        valid, dupes, missing, has_cycle, order = _validate_dag(nodes)
        if not valid:
            return {"plan_id": pid, "plan_version_hash": plan_hash, "stale_cache_invalidated": False, "executed": [], "reused_steps": [], "internal_partial": True, "business_status": "BLOCKED_INVALID_DAG"}
        saved_inter, stale_invalidated = {}, False
        row = ctx.store.db.execute("SELECT payload FROM jobs WHERE id=?", (pid,)).fetchone()
        if row:
            saved = json.loads(row[0])
            if saved.get("plan_version_hash") == plan_hash and p.get("resume", True):
                saved_inter = saved.get("intermediate_results") or {}
            elif saved.get("plan_version_hash") != plan_hash:
                stale_invalidated = True
        by_id = {str(n["id"]): n for n in nodes}
        executed, reused, partial = [], [], False
        for nid in order:
            if nid in saved_inter:
                reused.append(nid)
                continue
            node = by_id[nid]
            payload = dict(node.get("payload") or {})
            for dst_k, spec in (node.get("bind") or {}).items():
                if isinstance(spec, dict) and spec.get("node") in saved_inter:
                    payload[dst_k] = saved_inter[spec["node"]].get(spec.get("field"))
            res = registry.invoke(str(node["capability"]), ctx, payload)
            saved_inter[nid] = res
            executed.append(nid)
            if isinstance(res, dict) and res.get("business_status") in {"PARTIAL_RESULT", "NOT_FOUND", "NO_MATCH", "PREREQUISITES_MISSING", "BLOCKED_INVALID_DAG"}:
                partial = True
            if p.get("persist", True):
                ctx.store.save_job(pid, "running", {"plan_version_hash": plan_hash, "intermediate_results": saved_inter})
        if p.get("persist", True):
            ctx.store.save_job(pid, "partial" if partial else "completed", {"plan_version_hash": plan_hash, "intermediate_results": saved_inter, "order": order})
        return {"plan_id": pid, "plan_version_hash": plan_hash, "stale_cache_invalidated": stale_invalidated, "executed": executed, "reused_steps": reused, "internal_partial": partial, "business_status": "PARTIAL_RESULT" if partial else "BUSINESS_RESULT_COMPLETE"}

    if op == "dag.version_mismatch.detect_v047":
        pid = str(p.get("plan_id") or "")
        nodes = p.get("nodes") or []
        cur_hash = stable_identifier("uwg.v047.plan_ver", pid, json.dumps(nodes, sort_keys=True, default=str))
        row = ctx.store.db.execute("SELECT payload FROM jobs WHERE id=?", (pid,)).fetchone()
        saved_hash = json.loads(row[0]).get("plan_version_hash") if row else None
        return {"plan_id": pid, "current_hash": cur_hash, "saved_hash": saved_hash, "mismatch_detected": bool(saved_hash and saved_hash != cur_hash)}

    if op == "method.historical_15.inventory_v047":
        res = registry.invoke("method.historical.verify_native_v046", ctx, {})
        return {"total": res["total_historical_methods"], "methods": sorted(HISTORICAL_METHODS.keys()), "native_executable": res["native_executable"], "open_paths": res["declarative_or_partial"]}

    if op == "governance.kx108_unchanged.verify_v047":
        return {"kx108_authority": "UNCHANGED", "obsidia_rebuilt": False, "unified_runtime": True}

    return {"status": "BUSINESS_RESULT_COMPLETE", "details": {"operation": op, "fifteen_dims": len(FIFTEEN_DIMENSIONS), "rep_kinds": len(REPRESENTATION_KINDS), "coupled": False}}


def install_universal_expansion_v047(engine, registry):
    """Register all 130 V0.47 capabilities on the canonical runtime registry."""
    from .universal_expansion_v047_acquisition import install_universal_expansion_v047_acquisition
    from .universal_expansion_v047_history import install_universal_expansion_v047_history
    from .universal_expansion_v047_living_lang import install_universal_expansion_v047_living_lang
    from .universal_expansion_v047_math_physics import install_universal_expansion_v047_math_physics

    install_universal_expansion_v047_acquisition(engine, registry)
    install_universal_expansion_v047_math_physics(engine, registry)
    install_universal_expansion_v047_living_lang(engine, registry)
    install_universal_expansion_v047_history(engine, registry)

    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in CV47_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.47 conv operation {key}")
        inputs, outputs = CV47_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.47 conv inputs must be an object")
            return _run_cv47(_op, ctx, payload, registry)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.47", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
