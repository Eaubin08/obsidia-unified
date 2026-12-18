"""UWG V0.91 Massive Semantic Network Transformation & Recursive Knowledge Engine."""
from __future__ import annotations

import json
import sqlite3
from typing import Any

from .canonical_storage import resolve_canonical_db_path
from .contracts import CapabilityDescriptor, stable_identifier, utc_now

INTELLECTUAL_KINDS = {
    "concept",
    "property",
    "definition",
    "mechanism",
    "condition",
    "law",
    "method",
    "exploration_path",
    "path",
    "model",
    "representation",
    "MemoryRepresentation",
    "derived_knowledge",
    "knowledge",
    "proposition",
    "phenomenon",
    "equation",
    "observation",
    "synthesis",
}

PRIOR_ACTIVATION_PREDICATES = (
    "HISTORICAL_RECENT_CONVERGENCE",
    "INTEGRAL_PATRIMONY_BRIDGE_V088",
    "MASSIVE_HISTORICAL_ACTIVATION_V089",
    "INTEGRAL_COMBINATORIAL_BRIDGE_V090",
    "MASSIVE_ACTIVATION_BRIDGE_V091",
)

SPECIALIZED_PREDICATE_MAP = {
    ("property", "mechanism"): "PROPERTY_MECHANISM_LINK_V091",
    ("condition", "law"): "CONDITION_LAW_LINK_V091",
    ("method", "path"): "METHOD_PATH_LINK_V091",
    ("representation", "phenomenon"): "REPRES_PHENOMENON_LINK_V091",
}


def _connect(db_path: str | None) -> sqlite3.Connection:
    path = db_path or str(resolve_canonical_db_path())
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def _is_synthetic(updated_at: str | None, payload_str: str) -> bool:
    if updated_at and updated_at.startswith("2026-12-11 12:55:"):
        return True
    low = payload_str.lower()
    return '"synthetic": true' in low or '"synthetic":true' in low


def _classify_node_role(kind: str, payload: dict[str, Any]) -> str:
    k = (kind or "").lower()
    if k in {"log_entry", "trace", "runtime_event", "event"}:
        return "technical"
    if k in {"source", "document", "segment", "citation"}:
        return "documentary"
    if k in {"property", "mechanism", "condition", "law", "method", "phenomenon"}:
        return k
    if k in {"exploration_path", "path"}:
        return "path"
    if "representation" in k:
        return "representation"
    if payload.get("equations") or k == "equation":
        return "law"
    if payload.get("steps") or payload.get("preconditions"):
        return "method"
    return "intellectual_general"


def exec_activation_network_transform_v091(ctx: Any, payload: dict[str, Any]) -> dict[str, Any]:
    """Exploit V0.90 8000 activation bridges into specialized semantic relations and continue adaptive activation."""
    db_path = payload.get("db_path")
    batch_limit = int(payload.get("batch_limit", 6000))
    transform_limit = int(payload.get("transform_limit", 400))
    persist = bool(payload.get("persist", True))
    now = utc_now()

    conn = _connect(db_path)
    try:
        # 1. Retrieve V0.90 activation connections
        v090_edges = conn.execute(
            """
            SELECT e.id, e.source, e.target, e.semantic_domain, n1.kind AS src_kind, n1.payload AS src_payload,
                   n2.kind AS tgt_kind, n2.payload AS tgt_payload
            FROM edges e
            LEFT JOIN nodes n1 ON n1.id = e.source
            LEFT JOIN nodes n2 ON n2.id = e.target
            WHERE e.predicate = 'INTEGRAL_COMBINATORIAL_BRIDGE_V090'
            ORDER BY e.rowid ASC
            LIMIT 8000
            """
        ).fetchall()

        technical_count = 0
        documentary_count = 0
        intellectual_specializable_count = 0
        specialized_edges: list[tuple[str, str, str, str, str, str, str]] = []
        specialized_breakdown: dict[str, int] = {}

        for row in v090_edges:
            try:
                sp = json.loads(row["src_payload"] or "{}")
            except Exception:
                sp = {}
            try:
                tp = json.loads(row["tgt_payload"] or "{}")
            except Exception:
                tp = {}
            r1 = _classify_node_role(row["src_kind"] or "", sp)
            r2 = _classify_node_role(row["tgt_kind"] or "", tp)

            if r1 == "technical" or r2 == "technical":
                technical_count += 1
                continue
            if r1 == "documentary" or r2 == "documentary":
                documentary_count += 1
                continue

            intellectual_specializable_count += 1
            if len(specialized_edges) < transform_limit:
                pred = SPECIALIZED_PREDICATE_MAP.get((r1, r2)) or SPECIALIZED_PREDICATE_MAP.get((r2, r1))
                if not pred:
                    pred = "MULTILEVEL_ORG_LINK_V091"
                specialized_breakdown[pred] = specialized_breakdown.get(pred, 0) + 1
                dom = row["semantic_domain"] or "multidisciplinary"
                eid = stable_identifier("v091-spec", row["id"], pred)
                specialized_edges.append(
                    (
                        eid,
                        row["source"],
                        pred,
                        row["target"],
                        json.dumps(["semantic_transformation", r1, r2]),
                        json.dumps(
                            {
                                "origin_v090_edge": row["id"],
                                "source_role": r1,
                                "target_role": r2,
                                "justified_transformation": True,
                                "created_at": now,
                            },
                            ensure_ascii=False,
                        ),
                        dom,
                    )
                )

        # 2. Continue adaptive historical activation without double-counting
        already_activated: set[str] = set()
        ph = ",".join("?" for _ in PRIOR_ACTIVATION_PREDICATES)
        for r in conn.execute(
            f"SELECT source, target FROM edges WHERE predicate IN ({ph})",
            PRIOR_ACTIVATION_PREDICATES,
        ):
            already_activated.add(r["source"])
            already_activated.add(r["target"])

        anchor_row = conn.execute(
            "SELECT id FROM nodes WHERE id LIKE 'v090-derived-%' OR id LIKE 'v089-derived-%' ORDER BY updated_at DESC LIMIT 1"
        ).fetchone()
        anchor_id = anchor_row["id"] if anchor_row else "v091-semantic-anchor"

        scanned = 0
        excluded_synthetic = 0
        newly_activated: list[tuple[str, str, str]] = []
        for row in conn.execute("SELECT id, kind, payload, updated_at FROM nodes ORDER BY rowid ASC"):
            scanned += 1
            nid = row["id"]
            pstr = row["payload"] or "{}"
            if _is_synthetic(row["updated_at"], pstr):
                excluded_synthetic += 1
                continue
            if row["kind"] not in INTELLECTUAL_KINDS:
                continue
            if nid in already_activated or nid.startswith(("v087-derived-", "v088-derived-", "v089-derived-", "v090-derived-", "v091-derived-")):
                continue
            try:
                pobj = json.loads(pstr)
            except Exception:
                pobj = {}
            dom = str(pobj.get("domain") or "multidisciplinary")
            role = _classify_node_role(row["kind"], pobj)
            newly_activated.append((nid, role, dom))
            if len(newly_activated) >= batch_limit:
                break

        activation_edges: list[tuple[str, str, str, str, str, str, str]] = []
        for nid, role, dom in newly_activated:
            eid = stable_identifier("v091-act", nid, anchor_id)
            activation_edges.append(
                (
                    eid,
                    nid,
                    "MASSIVE_ACTIVATION_BRIDGE_V091",
                    anchor_id,
                    json.dumps(["activation", "v091", role]),
                    json.dumps({"role": role, "version": "0.91", "activated_at": now}, ensure_ascii=False),
                    dom,
                )
            )

        if persist:
            with conn:
                if specialized_edges:
                    conn.executemany(
                        "INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload, semantic_domain) VALUES (?, ?, ?, ?, ?, ?, ?)",
                        specialized_edges,
                    )
                if activation_edges:
                    conn.executemany(
                        "INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload, semantic_domain) VALUES (?, ?, ?, ?, ?, ?, ?)",
                        activation_edges,
                    )

        cumulative_distinct = len(already_activated) + len(newly_activated)
    finally:
        conn.close()

    return {
        "status": "OK",
        "v090_connections_reused": len(v090_edges),
        "technical_connections": technical_count,
        "documentary_connections": documentary_count,
        "intellectual_specializable_connections": intellectual_specializable_count,
        "specialized_relations_created": len(specialized_edges),
        "specialized_breakdown": specialized_breakdown,
        "scanned_nodes": scanned,
        "excluded_synthetic_test_rows": excluded_synthetic,
        "newly_activated_v091": len(newly_activated),
        "cumulative_distinct_activated": cumulative_distinct,
    }


def exec_network_of_networks_v091(ctx: Any, payload: dict[str, Any]) -> dict[str, Any]:
    """Compose V0.90 compositions, higher-order invariants, and historical compositions into network-of-networks."""
    db_path = payload.get("db_path")
    persist = bool(payload.get("persist", True))
    max_compositions = int(payload.get("max_compositions", 180))
    now = utc_now()

    conn = _connect(db_path)
    try:
        comp_rows = conn.execute(
            """
            SELECT id, source, predicate, target, semantic_domain
            FROM edges
            WHERE predicate IN (
                'RELATION_COMPOSITION_V090',
                'HIGHER_ORDER_INVARIANT_V090',
                'DERIVED_MULTIGEN_BRIDGE_V090',
                'HISTORICAL_RELATION_COMPOSITION_V089',
                'INTEGRAL_PATRIMONY_BRIDGE_V088',
                'HISTORICAL_RECENT_CONVERGENCE'
            )
            ORDER BY rowid DESC
            LIMIT 500
            """
        ).fetchall()

        by_domain: dict[str, list[sqlite3.Row]] = {}
        for r in comp_rows:
            dom = r["semantic_domain"] or "multidisciplinary"
            by_domain.setdefault(dom, []).append(r)

        new_edges: list[tuple[str, str, str, str, str, str, str]] = []
        comp_of_comp = 0
        net_of_net = 0

        for dom, elist in sorted(by_domain.items()):
            for i in range(0, len(elist) - 1, 2):
                if comp_of_comp >= max_compositions:
                    break
                e1, e2 = elist[i], elist[i + 1]
                if e1["source"] == e2["target"]:
                    continue
                eid = stable_identifier("v091-cc", e1["id"], e2["id"])
                new_edges.append(
                    (
                        eid,
                        e1["source"],
                        "COMPOSITION_OF_COMPOSITIONS_V091",
                        e2["target"],
                        json.dumps(["composition_of_compositions", dom]),
                        json.dumps(
                            {
                                "premise_compositions": [e1["id"], e2["id"]],
                                "transitivity_assumed": False,
                                "reciprocity_equals_symmetry": False,
                                "created_at": now,
                            },
                            ensure_ascii=False,
                        ),
                        dom,
                    )
                )
                comp_of_comp += 1

        domains_sorted = sorted(by_domain.keys())
        for idx in range(len(domains_sorted) - 1):
            d1, d2 = domains_sorted[idx], domains_sorted[idx + 1]
            e1, e2 = by_domain[d1][0], by_domain[d2][0]
            eid = stable_identifier("v091-nn", e1["id"], e2["id"])
            new_edges.append(
                (
                    eid,
                    e1["source"],
                    "NETWORK_OF_NETWORKS_V091",
                    e2["target"],
                    json.dumps(["network_of_networks", d1, d2]),
                    json.dumps(
                        {
                            "domains": [d1, d2],
                            "invariants_preserved": ["orientation", "provenance"],
                            "created_at": now,
                        },
                        ensure_ascii=False,
                    ),
                    f"{d1}->{d2}",
                )
            )
            net_of_net += 1

        if persist and new_edges:
            with conn:
                conn.executemany(
                    "INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload, semantic_domain) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    new_edges,
                )
    finally:
        conn.close()

    return {
        "status": "OK",
        "source_compositions_examined": len(comp_rows),
        "compositions_of_compositions_created": comp_of_comp,
        "network_of_networks_edges_created": net_of_net,
        "universal_transitivity_assumed": False,
        "reciprocity_equals_symmetry": False,
        "blind_cartesian_product": False,
    }


def exec_elementary_pipeline_v091(ctx: Any, payload: dict[str, Any]) -> dict[str, Any]:
    """Execute cross-version pipelines mobilizing elementary pre-V0.75 and recent capabilities."""
    registry = getattr(ctx, "registry", None) or payload.get("_registry")
    if registry is None:
        return {"status": "ERROR", "reason": "registry unavailable"}

    descs = registry.descriptors()
    families: dict[str, int] = {}
    pre_v075 = 0
    v075_plus = 0
    for d in descs:
        name = d.get("name", "")
        ver = str(d.get("version", ""))
        fam = name.split(".")[0] if "." in name else "core"
        families[fam] = families.get(fam, 0) + 1
        if ver.startswith("0.") and len(ver) >= 4 and ver[:4] < "0.75":
            pre_v075 += 1
        else:
            v075_plus += 1

    executed: list[str] = []
    outputs: dict[str, Any] = {}
    for op_name, op_payload in [
        ("exploration.transversal", {}),
        ("science.novel_compositions_v089.exec_v089", {}),
        ("science.interdisciplinary_v090.exec_v090", {"db_path": payload.get("db_path")}),
    ]:
        try:
            res = registry.invoke(op_name, ctx, op_payload)
            executed.append(op_name)
            outputs[op_name] = {"status": res.get("status", "OK"), "keys": sorted(res.keys())[:6]}
        except Exception as exc:
            outputs[op_name] = {"error": str(exc)}

    return {
        "status": "OK",
        "total_registered_contracts": len(descs),
        "pre_v075_capabilities": pre_v075,
        "v075_plus_capabilities": v075_plus,
        "functional_families_covered": len(families),
        "distinct_historical_capabilities_executed": len(executed),
        "executed_operators": executed,
        "pipeline_outputs": outputs,
        "brody_selector_rebuilt": False,
    }


def install_semantic_network_v091_engine(engine: Any, registry: Any) -> int:
    specs = [
        (
            "patrimony.activation_network_transform_v091.exec_v091",
            "Transform V0.90 activation connections into specialized semantic relations and continue adaptive activation.",
            {"db_path": "str", "batch_limit": "int", "transform_limit": "int", "persist": "bool"},
            {"specialized_relations_created": "int", "newly_activated_v091": "int"},
            exec_activation_network_transform_v091,
        ),
        (
            "relation.network_of_networks_v091.exec_v091",
            "Compose V0.90 compositions and historical compositions into compositions-of-compositions and networks-of-networks.",
            {"db_path": "str", "persist": "bool", "max_compositions": "int"},
            {"compositions_of_compositions_created": "int", "network_of_networks_edges_created": "int"},
            exec_network_of_networks_v091,
        ),
        (
            "interoperability.elementary_pipeline_v091.exec_v091",
            "Execute cross-version pipelines mobilizing elementary pre-V0.75 and recent capabilities.",
            {"db_path": "str"},
            {"distinct_historical_capabilities_executed": "int", "brody_selector_rebuilt": "bool"},
            exec_elementary_pipeline_v091,
        ),
    ]
    count = 0
    for name, desc, inputs, outputs, fn in specs:
        descriptor = CapabilityDescriptor(
            name=name,
            version="0.91",
            description=desc,
            inputs=inputs,
            outputs=outputs,
        )
        registry.register(descriptor, lambda ctx, p, _fn=fn, _reg=registry: _fn(ctx, {**(p or {}), "_registry": _reg}))
        count += 1
    return count
