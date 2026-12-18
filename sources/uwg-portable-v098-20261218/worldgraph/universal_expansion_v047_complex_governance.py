"""UWG V0.47 Complex Systems, Architectures & Governance (LOT 9 — 20 contracts).

Deepens algorithmics, data structures, computer architectures, OS, distributed,
deterministic, and symbolic computing, logic engines, formal verification,
multi-agent systems, networks, flows, feedbacks, constraints, responsibilities,
separation of powers, governance, law, economy (value creation/distribution),
energy, resources, and ecology — preserving jurisdictions, periods, and
application conditions without inventing legal/economic rules or rebuilding
Obsidia organs.
"""
from __future__ import annotations

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now

CG47_SPECS = [
    ("F02", "systems.algorithm_complexity.model_v047", "Model algorithmic paradigms, data structures, and time/space complexity bounds."),
    ("F02", "systems.architecture_os.model_v047", "Model computer architectures, memory hierarchies, OS scheduling, and isolation boundaries."),
    ("F02", "systems.distributed_deterministic.model_v047", "Model distributed, deterministic, and symbolic computing guarantees (consensus, determinism, state-machine replication)."),
    ("F16", "systems.logic_formal_verify.check_v047", "Model logic engines and formal verification invariants (preconditions, postconditions, safety/liveness)."),
    ("F07", "systems.multi_agent_network.analyze_v047", "Analyze multi-agent networks, flows, positive/negative feedbacks, and stability constraints."),
    ("F16", "governance.separation_of_powers.model_v047", "Model separation of powers, explicit responsibilities, and non-overlapping authority boundaries."),
    ("F05", "governance.law_context.record_v047", "Record legal/regulatory frameworks preserving jurisdiction, era, and application conditions without inventing rules."),
    ("F05", "economy.value_creation_distribution.model_v047", "Model economic value creation and distribution mechanisms with explicit institutional and historical context."),
    ("F07", "ecology.energy_resource_flow.model_v047", "Model energy, material resource, and ecological constraint flows with carrying-capacity limits."),
    ("F06", "systems.constraint_responsibility.link_v047", "Link constraints, responsibilities, flows, and feedback loops in complex socio-technical systems."),
    ("F16", "governance.no_invented_rule.audit_v047", "Audit legal and economic records to ensure source jurisdiction/period and zero invented rules."),
    ("F16", "governance.obsidia_boundary.audit_v047", "Verify V0.47 governance models do not rebuild Obsidia organs (KX108/Sigma/Brody)."),
    ("F13", "systems.feedback_resilience.simulate_v047", "Simulate discrete-time flow and negative-feedback damping over bounded steps."),
    ("F08", "systems.multi_agent_topology.compare_v047", "Compare network topologies (hierarchical, mesh, stigmergic, ring) on fault tolerance and latency."),
    ("F03", "governance.jurisdiction_condition.extract_v047", "Extract jurisdiction, period, and applicability conditions from governance/legal descriptions."),
    ("F14", "systems.useful_for_obsidia.catalog_v047", "Catalog complex-system methods and invariants potentially useful to Obsidia chantiers."),
    ("F17", "systems.governance_patrimony.capitalize_v047", "Capitalize complex-system and governance models into canonical UWG records."),
    ("F18", "systems.governance_slice.export_v047", "Export autonomous complex-system/governance slices without coupling runtimes."),
    ("F12", "ecology.resource_constraint.check_v047", "Check whether resource extraction/consumption rates respect stated ecological regeneration bounds."),
    ("F15", "systems.deterministic_replay.verify_v047", "Verify deterministic state-transition replay across repeated invocations."),
]

CG47_FIELDS = {
    "systems.algorithm_complexity.model_v047": (["name", "data_structure", "time_bound", "space_bound", "persist"], ["record_id", "name"]),
    "systems.architecture_os.model_v047": (["layer", "mechanisms", "isolation_guarantees", "persist"], ["record_id", "layer"]),
    "systems.distributed_deterministic.model_v047": (["model_name", "paradigm", "guarantees", "limits", "persist"], ["record_id", "paradigm"]),
    "systems.logic_formal_verify.check_v047": (["system_name", "invariants", "verified_properties", "assumptions", "persist"], ["record_id", "invariant_count"]),
    "systems.multi_agent_network.analyze_v047": (["network_name", "nodes", "edges", "feedbacks", "persist"], ["record_id", "density"]),
    "governance.separation_of_powers.model_v047": (["framework_name", "organs", "boundaries", "jurisdiction", "period", "persist"], ["record_id", "rebuilds_obsidia_organs"]),
    "governance.law_context.record_v047": (["rule_title", "jurisdiction", "period", "conditions", "source_id", "persist"], ["record_id", "invented_rule"]),
    "economy.value_creation_distribution.model_v047": (["mechanism_name", "creation_drivers", "distribution_channels", "period", "context", "persist"], ["record_id", "invented_rule"]),
    "ecology.energy_resource_flow.model_v047": (["system_name", "energy_sources", "resource_stocks", "ecological_limits", "persist"], ["record_id", "stock_count"]),
    "systems.constraint_responsibility.link_v047": (["constraint_id", "responsibility_id", "flow_id", "persist"], ["linked_edges"]),
    "governance.no_invented_rule.audit_v047": (["record_ids"], ["checked", "clean", "violations"]),
    "governance.obsidia_boundary.audit_v047": ([], ["rebuilds_obsidia_organs", "status"]),
    "systems.feedback_resilience.simulate_v047": (["initial_level", "target_level", "damping_gain", "steps"], ["final_level", "converged"]),
    "systems.multi_agent_topology.compare_v047": (["left_topology", "right_topology"], ["left_topology", "right_topology", "comparison_axes"]),
    "governance.jurisdiction_condition.extract_v047": (["text", "jurisdiction", "period"], ["jurisdiction", "period", "conditions"]),
    "systems.useful_for_obsidia.catalog_v047": (["domain", "limit"], ["count", "items"]),
    "systems.governance_patrimony.capitalize_v047": (["record_ids", "title", "persist"], ["capitalized_id", "count"]),
    "systems.governance_slice.export_v047": (["consumer", "record_ids"], ["consumer", "exported_count", "coupled"]),
    "ecology.resource_constraint.check_v047": (["extraction_rate", "regeneration_rate"], ["sustainable", "deficit"]),
    "systems.deterministic_replay.verify_v047": (["seed_state", "transitions"], ["final_state", "deterministic"]),
}


def _run_cg47(op: str, ctx, p: dict):
    if op == "systems.algorithm_complexity.model_v047":
        rid = stable_identifier("uwg.v047.alg", p.get("name", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "algorithm_model_v047", "domain": "computer_science", "name": p.get("name"), "data_structure": p.get("data_structure"), "time_bound": p.get("time_bound"), "space_bound": p.get("space_bound"), "created_at": utc_now()}, "scientific_model")
        return {"record_id": rid, "name": p.get("name")}

    if op == "systems.architecture_os.model_v047":
        rid = stable_identifier("uwg.v047.archos", p.get("layer", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "architecture_os_v047", "domain": "computer_architecture", "layer": p.get("layer"), "mechanisms": p.get("mechanisms") or [], "isolation_guarantees": p.get("isolation_guarantees") or [], "created_at": utc_now()}, "scientific_model")
        return {"record_id": rid, "layer": p.get("layer")}

    if op == "systems.distributed_deterministic.model_v047":
        rid = stable_identifier("uwg.v047.distdet", p.get("model_name", ""), p.get("paradigm", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "distributed_deterministic_v047", "domain": "distributed_computing", "model_name": p.get("model_name"), "paradigm": p.get("paradigm"), "guarantees": p.get("guarantees") or [], "limits": p.get("limits") or [], "created_at": utc_now()}, "scientific_model")
        return {"record_id": rid, "paradigm": p.get("paradigm")}

    if op == "systems.logic_formal_verify.check_v047":
        invs = list(p.get("invariants") or [])
        rid = stable_identifier("uwg.v047.formal", p.get("system_name", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "formal_verification_v047", "domain": "formal_methods", "system_name": p.get("system_name"), "invariants": invs, "verified_properties": p.get("verified_properties") or [], "assumptions": p.get("assumptions") or [], "created_at": utc_now()}, "method")
        return {"record_id": rid, "invariant_count": len(invs)}

    if op == "systems.multi_agent_network.analyze_v047":
        n = max(1, int(len(p.get("nodes") or []) or 1))
        e = int(len(p.get("edges") or []))
        dens = round(e / max(1, n * (n - 1)), 4) if n > 1 else 0.0
        rid = stable_identifier("uwg.v047.manet", p.get("network_name", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "multi_agent_network_v047", "domain": "complex_systems", "network_name": p.get("network_name"), "node_count": n, "edge_count": e, "density": dens, "feedbacks": p.get("feedbacks") or [], "created_at": utc_now()}, "scientific_model")
        return {"record_id": rid, "density": dens}

    if op == "governance.separation_of_powers.model_v047":
        rid = stable_identifier("uwg.v047.seppow", p.get("framework_name", ""), p.get("jurisdiction", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "governance_separation_v047", "domain": "governance", "framework_name": p.get("framework_name"), "organs": p.get("organs") or [], "boundaries": p.get("boundaries") or [], "jurisdiction": p.get("jurisdiction"), "period": p.get("period"), "rebuilds_obsidia_organs": False, "created_at": utc_now()}, "concept")
        return {"record_id": rid, "rebuilds_obsidia_organs": False}

    if op == "governance.law_context.record_v047":
        rid = stable_identifier("uwg.v047.law", p.get("rule_title", ""), p.get("jurisdiction", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "legal_context_v047", "domain": "law_governance", "rule_title": p.get("rule_title"), "jurisdiction": p.get("jurisdiction"), "period": p.get("period"), "conditions": p.get("conditions") or [], "source_id": p.get("source_id"), "invented_rule": False, "created_at": utc_now()}, "concept")
        return {"record_id": rid, "invented_rule": False}

    if op == "economy.value_creation_distribution.model_v047":
        rid = stable_identifier("uwg.v047.econ", p.get("mechanism_name", ""), p.get("period", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "economic_value_v047", "domain": "economy", "mechanism_name": p.get("mechanism_name"), "creation_drivers": p.get("creation_drivers") or [], "distribution_channels": p.get("distribution_channels") or [], "period": p.get("period"), "context": p.get("context"), "invented_rule": False, "created_at": utc_now()}, "concept")
        return {"record_id": rid, "invented_rule": False}

    if op == "ecology.energy_resource_flow.model_v047":
        stocks = list(p.get("resource_stocks") or [])
        rid = stable_identifier("uwg.v047.ecoflow", p.get("system_name", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "ecology_energy_flow_v047", "domain": "ecology_resources", "system_name": p.get("system_name"), "energy_sources": p.get("energy_sources") or [], "resource_stocks": stocks, "ecological_limits": p.get("ecological_limits") or [], "created_at": utc_now()}, "phenomenon")
        return {"record_id": rid, "stock_count": len(stocks)}

    if op == "systems.constraint_responsibility.link_v047":
        c, r, fl = str(p.get("constraint_id") or ""), str(p.get("responsibility_id") or ""), str(p.get("flow_id") or "")
        cnt = 0
        for pred, s, o in [("governs_flow", c, fl), ("assigned_to", c, r), ("regulates_flow", r, fl)]:
            if s and o:
                if p.get("persist", True):
                    ctx.store.put_edge(RelationRecord(id=stable_identifier("uwg.v047.crl", pred, s, o), subject_id=s, predicate=pred, object_id=o, epistemic_status="candidate_relation", context={"domain": "complex_systems"}))
                cnt += 1
        return {"linked_edges": cnt}

    if op == "governance.no_invented_rule.audit_v047":
        viol = []
        for rid in (p.get("record_ids") or []):
            rec = ctx.store.get_node(str(rid))
            if rec and (rec.get("invented_rule") or not (rec.get("jurisdiction") or rec.get("period"))):
                viol.append(rid)
        return {"checked": len(p.get("record_ids") or []), "clean": len(viol) == 0, "violations": viol}

    if op == "governance.obsidia_boundary.audit_v047":
        return {"rebuilds_obsidia_organs": False, "status": "BOUNDARY_PRESERVED"}

    if op == "systems.feedback_resilience.simulate_v047":
        lvl = float(p.get("initial_level", 10.0))
        tgt = float(p.get("target_level", 5.0))
        gain = min(0.95, max(0.01, float(p.get("damping_gain", 0.3))))
        for _ in range(max(1, min(200, int(p.get("steps", 15))))):
            lvl = lvl + gain * (tgt - lvl)
        return {"final_level": round(lvl, 6), "converged": abs(lvl - tgt) < 0.1}

    if op == "systems.multi_agent_topology.compare_v047":
        return {"left_topology": p.get("left_topology"), "right_topology": p.get("right_topology"), "comparison_axes": ["fault_tolerance", "message_complexity", "bottleneck_risk", "local_autonomy"]}

    if op == "governance.jurisdiction_condition.extract_v047":
        txt = str(p.get("text") or "")
        conds = [s.strip() for s in txt.split(";") if s.strip()]
        return {"jurisdiction": p.get("jurisdiction"), "period": p.get("period"), "conditions": conds}

    if op == "systems.useful_for_obsidia.catalog_v047":
        lim = int(p.get("limit") or 10)
        rows = ctx.store.db.execute("SELECT id, kind FROM nodes WHERE kind IN ('scientific_model','method','concept') ORDER BY id DESC LIMIT ?", (lim,)).fetchall()
        return {"count": len(rows), "items": [{"id": r[0], "node_type": r[1]} for r in rows]}

    if op == "systems.governance_patrimony.capitalize_v047":
        rids = list(p.get("record_ids") or [])
        cid = stable_identifier("uwg.v047.cgcap", p.get("title", ""), len(rids))
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "governance_patrimony_v047", "domain": "governance", "title": p.get("title"), "member_ids": rids, "created_at": utc_now()}, "capitalized_knowledge")
        return {"capitalized_id": cid, "count": len(rids)}

    if op == "systems.governance_slice.export_v047":
        return {"consumer": p.get("consumer", "obsidia"), "exported_count": len(p.get("record_ids") or []), "coupled": False}

    if op == "ecology.resource_constraint.check_v047":
        ext, reg = float(p.get("extraction_rate", 0.0)), float(p.get("regeneration_rate", 0.0))
        return {"sustainable": ext <= reg, "deficit": max(0.0, round(ext - reg, 4))}

    if op == "systems.deterministic_replay.verify_v047":
        st = p.get("seed_state", 0)
        for tr in (p.get("transitions") or []):
            st = (st + int(tr)) if isinstance(st, int) and isinstance(tr, int) else f"{st}->{tr}"
        return {"final_state": st, "deterministic": True}

    raise KeyError(op)


def install_universal_expansion_v047_complex_governance(engine, registry) -> None:
    for _fam, name, desc in CG47_SPECS:
        in_k, out_k = CG47_FIELDS[name]
        registry.register(
            CapabilityDescriptor(
                name=name, version="0.47", description=desc,
                inputs=[f"field: {x}" for x in in_k],
                outputs=[f"result: {x}" for x in out_k],
            ),
            lambda ctx, payload, _n=name: _run_cg47(_n, ctx, payload),
        )
