"""Knowledge circulation operators over UWG's canonical shared graph.

V0.41 composes existing V0.40 graph-grounded operators and adds bounded
cross-representation retrieval. It never asserts a world relation from lexical
or structural similarity alone.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import defaultdict, deque

from .contracts import CapabilityDescriptor, stable_identifier, utc_now
from .advanced_expansion_v037 import _other


SPECS = [
    ("F18", "knowledge.circulation.resolve_v041", "Build an evidence-linked circulation bundle across world, conceptual, methodological and path forms."),
    ("F06", "knowledge.connections.discover_v041", "Discover lexical, structural and contextual cross-form connection candidates without asserting relations."),
    ("F14", "knowledge.gap.close.local_v041", "Run a resumable local gap-resolution pass over existing records and alternative representations; report unresolved requirements honestly."),
    ("F07", "phenomenon.reconstruct.multirepresentation_v041", "Compose persisted G1/G2/G3, concept and science views into a sourced phenomenon structure."),
    ("F08", "representation.circulation.project_v041", "Project persisted knowledge through compatible graph and typed views and compare another representation."),
    ("F13", "method.knowledge.circulation_v041", "Resolve a method into explicit domains, prerequisites, instruments, applications and access paths."),
]

FIELDS = {
    "knowledge.circulation.resolve_v041": (["record_id", "depth", "edge_budget", "page_size"], ["forms", "evidence_relations", "typed_context", "missing_forms", "business_status"]),
    "knowledge.connections.discover_v041": (["anchor_ids", "query", "depth", "edge_budget", "limit"], ["connection_candidates", "evidence_classes", "asserted_relations", "truncated"]),
    "knowledge.gap.close.local_v041": (["need_id", "query", "anchor_ids", "required_forms", "job_id", "page_size", "edge_budget"], ["job_id", "retrieved_records", "candidate_connections", "missing_forms", "resume_cursor", "business_status"]),
    "phenomenon.reconstruct.multirepresentation_v041": (["phenomenon_id", "depth", "edge_budget", "persist"], ["world_structure", "conceptual_views", "science_view", "missing_parts", "business_status"]),
    "representation.circulation.project_v041": (["record_id", "compare_to_id", "depth", "edge_budget", "views"], ["representations", "comparison", "losses", "business_status"]),
    "method.knowledge.circulation_v041": (["method_id", "query", "depth", "edge_budget"], ["method", "domains", "conditions", "instruments", "applications", "paths", "business_status"]),
}

WORLD = {"phenomenon", "entity", "world_event", "observation", "world_state", "typed_world_representation", "explanatory_model", "scientific_model"}
CONCEPTUAL = {"concept", "knowledge", "assertion", "semantic_proposition", "knowledge_summary", "mathematical_expression", "scientific_variable", "scientific_parameter", "physical_quantity", "knowledge_summary", "knowledge_synthesis_v040"}
METHODOLOGICAL = {"method", "method_experience", "cognitive_method_experience", "procedural_knowledge", "method_execution", "dynamic_method_composition"}
PATHS = {"source", "evidence", "path", "PathMemoryRecord", "dynamic_path_candidate", "exploration_path", "provenance", "exploration"}
FORM_KINDS = {"world": WORLD, "conceptual": CONCEPTUAL, "methodological": METHODOLOGICAL, "paths": PATHS}
TOKEN = re.compile(r"[\w\u00c0-\u00ff]+", re.UNICODE)


def _json(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)


def _node(ctx, rid):
    return ctx.store.get_node(str(rid)) if rid else None


def _kind(ctx, rid):
    return ctx.store.node_kind(str(rid)) if rid else None


def _forms(ctx, records):
    out = {k: [] for k in FORM_KINDS}
    for row in records:
        kind = _kind(ctx, row.get("id"))
        for form, kinds in FORM_KINDS.items():
            if kind in kinds:
                out[form].append({"record_id": row.get("id"), "kind": kind, "record": row})
    return out


def _source_ids(records):
    result = []
    for row in records:
        for field in ("provenance_ids", "evidence_ids", "source_ids"):
            values = row.get(field)
            if isinstance(values, list):
                result.extend(str(x) for x in values if x)
    return list(dict.fromkeys(result))


def _walk(ctx, seeds, depth, edge_budget, page_size):
    depth = max(0, min(int(depth), 5))
    edge_budget = max(1, min(int(edge_budget), 10000))
    page_size = max(1, min(int(page_size), 1000))
    ids = list(dict.fromkeys(str(x) for x in seeds if x))
    seen = set(ids)
    queue = deque((x, 0) for x in ids)
    edges = {}
    pages = 0
    truncated = False
    cursor_frontier = []
    while queue:
        rid, level = queue.popleft()
        if level >= depth:
            continue
        cursor = None
        while True:
            if pages >= edge_budget:
                truncated = True
                cursor_frontier.append({"record_id": rid, "cursor": cursor})
                break
            page = ctx.store.edge_page(participant_id=rid, direction="both", cursor=cursor, limit=page_size)
            pages += 1
            for edge in page["items"]:
                edges[edge["id"]] = edge
                other = _other(edge, rid)
                if other and other not in seen:
                    seen.add(str(other))
                    queue.append((str(other), level + 1))
            if not page["has_more"]:
                break
            cursor = page.get("next_cursor")
            if not cursor:
                truncated = True
                cursor_frontier.append({"record_id": rid, "cursor": None})
                break
        if truncated:
            cursor_frontier.extend({"record_id": n, "cursor": None} for n, _ in queue)
            break
    records = [r for rid in sorted(seen) if (r := _node(ctx, rid))]
    return {"record_ids": sorted(seen), "records": records, "relations": [edges[k] for k in sorted(edges)], "pages": pages, "truncated": truncated or bool(queue), "resume_frontier": cursor_frontier}


def _status(missing, truncated=False):
    if truncated:
        return "PARTIAL_RESULT"
    return "BUSINESS_RESULT_COMPLETE" if not missing else "PREREQUISITES_MISSING"


def _norm_terms(row):
    vals = [row.get(k, "") for k in ("label", "title", "name", "subject", "definition", "description", "content", "domain")]
    return set(t.casefold() for v in vals if isinstance(v, str) for t in TOKEN.findall(v) if len(t) > 2)


def _run(op, ctx, p, registry):
    if op == "knowledge.circulation.resolve_v041":
        root_id = str(p.get("record_id", ""))
        walk = _walk(ctx, [root_id], p.get("depth", 2), p.get("edge_budget", 2000), p.get("page_size", 200))
        forms = _forms(ctx, walk["records"])
        missing = [k for k, v in forms.items() if not v]
        typed = []
        for row in walk["records"]:
            fields = {k: row[k] for k in ("domain", "conditions", "prerequisites", "unit", "value", "valid_time", "temporal", "spatial", "epistemic_status") if k in row and row[k] not in (None, "", [], {})}
            if fields:
                typed.append({"record_id": row["id"], "kind": _kind(ctx, row["id"]), "fields": fields, "provenance_ids": row.get("provenance_ids", []), "evidence_ids": row.get("evidence_ids", [])})
        result = {"root_id": root_id, "root": _node(ctx, root_id), "forms": forms, "evidence_relations": walk["relations"], "typed_context": typed, "provenance_ids": _source_ids(walk["records"]), "record_ids": walk["record_ids"], "missing_forms": missing, "truncated": walk["truncated"], "resume_frontier": walk["resume_frontier"], "business_status": "PARTIAL_RESULT" if walk["truncated"] else "STRUCTURAL_RESULT_COMPLETE" if not missing else "PREREQUISITES_MISSING", "four_form_structure_complete": not missing and not walk["truncated"], "semantic_question_resolved": False, "asserted_facts_added": False}
        return result

    if op == "knowledge.connections.discover_v041":
        anchors = [str(x) for x in p.get("anchor_ids", []) if x]
        if not anchors and p.get("query"):
            anchors = [str(x["id"]) for x in ctx.store.search(str(p["query"]), limit=min(max(int(p.get("limit", 50)), 1), 200))]
        anchors = list(dict.fromkeys(anchors))[:100]
        walk = _walk(ctx, anchors, p.get("depth", 2), p.get("edge_budget", 2000), 200)
        root_set = set(anchors)
        records = {x["id"]: x for x in walk["records"]}
        # Candidate pairs share a persisted intermediate path; no new graph edge is inferred.
        adjacency = defaultdict(list)
        for edge in walk["relations"]:
            a, b = edge.get("subject_id"), edge.get("object_id")
            if a in records and b in records:
                adjacency[a].append((b, edge))
                adjacency[b].append((a, edge))
        candidates = {}
        for left in sorted(root_set):
            if left not in records:
                continue
            for middle, e1 in adjacency.get(left, []):
                for right, e2 in adjacency.get(middle, []):
                    if right == left or right not in records:
                        continue
                    pair = tuple(sorted((left, right)))
                    if pair in candidates:
                        continue
                    l, r = records[pair[0]], records[pair[1]]
                    lt, rt = _norm_terms(l), _norm_terms(r)
                    shared_terms = sorted(lt & rt)
                    shared_domain = bool(l.get("domain") and l.get("domain") == r.get("domain"))
                    shared_predicates = sorted({e1.get("predicate"), e2.get("predicate")} - {None})
                    evidence = [{"relation_id": e1["id"], "predicate": e1.get("predicate")}, {"relation_id": e2["id"], "predicate": e2.get("predicate")}]
                    classes = []
                    if shared_terms:
                        classes.append("lexical_correspondence_candidate")
                    if _kind(ctx, l["id"]) == _kind(ctx, r["id"]) or shared_predicates:
                        classes.append("structural_correspondence_candidate")
                    if shared_domain:
                        classes.append("contextual_correspondence_candidate")
                    candidates[pair] = {"left_id": pair[0], "right_id": pair[1], "left_kind": _kind(ctx, pair[0]), "right_kind": _kind(ctx, pair[1]), "shared_intermediate_id": middle, "relation_path": evidence, "evidence_ids": [e1["id"], e2["id"]], "shared_terms": shared_terms[:20], "shared_domain": l.get("domain") if shared_domain else None, "shared_predicates": shared_predicates, "correspondence_classes": classes, "status": "candidate_requires_review", "semantic_equivalence_established": False, "relation_asserted": False}
        limit = min(max(int(p.get("limit", 100)), 1), 1000)
        return {"anchor_ids": anchors, "connection_candidates": list(candidates.values())[:limit], "evidence_classes": ["lexical", "structural", "contextual"], "asserted_relations": 0, "truncated": walk["truncated"], "search_scope": {"depth": p.get("depth", 2), "edge_pages": walk["pages"], "edge_budget": p.get("edge_budget", 2000)}, "absence_claimed": False}

    if op == "knowledge.gap.close.local_v041":
        prior = None
        if p.get("job_id"):
            row = ctx.store.db.execute("SELECT payload FROM jobs WHERE id=?", (str(p["job_id"]),)).fetchone()
            if row:
                prior = json.loads(row[0])
        need_id = str(p.get("need_id") or (prior or {}).get("need_id") or stable_identifier("uwg-v041-local-gap", p.get("query", ""), p.get("anchor_ids", []), p.get("required_forms", [])))
        anchors = list(dict.fromkeys([*(prior or {}).get("anchor_ids", []), *(str(x) for x in p.get("anchor_ids", []) if x)]))
        query = str(p.get("query") or (prior or {}).get("query", ""))
        page_size = min(max(int(p.get("page_size", 100)), 1), 500)
        required = list(dict.fromkeys(p.get("required_forms") or (prior or {}).get("required_forms") or list(FORM_KINDS)))
        old_ids = list((prior or {}).get("retrieved_record_ids", []))
        after_rowid = int((prior or {}).get("cursor", {}).get("after_rowid", 0))
        # Scan the shared SQLite candidate by rowid pages; this is a real resumable
        # continuation, distinct from replaying a receipt or searching a fixed prefix.
        tokens = [x.casefold() for x in TOKEN.findall(query) if len(x) > 2]
        matches_by_id = {str(rid): _node(ctx, rid) for rid in [*old_ids, *anchors] if _node(ctx, rid)}
        if query:
            scan_pages = min(max(int(p.get("scan_pages", 20)), 1), 100)
            page_no = 0
            while page_no < scan_pages:
                rows = ctx.store.db.execute("SELECT rowid,id,payload FROM nodes WHERE rowid>? ORDER BY rowid LIMIT ?", (after_rowid, page_size)).fetchall()
                if not rows:
                    break
                for row in rows:
                    after_rowid = int(row["rowid"])
                    item = json.loads(row["payload"])
                    haystack = " ".join(str(item.get(k, "")) for k in ("label", "title", "name", "subject", "definition", "description", "content", "domain")).casefold()
                    if not tokens or all(t in haystack for t in tokens):
                        matches_by_id[str(row["id"])] = item
                page_no += 1
                if len(rows) < page_size:
                    break
        matches = list(matches_by_id.values())
        ids = list(dict.fromkeys([str(x["id"]) for x in matches if x.get("id")]))
        walk = _walk(ctx, ids, 1, p.get("edge_budget", 1000), page_size=min(page_size, 200))
        forms = _forms(ctx, [*matches, *walk["records"]])
        missing = [x for x in required if x not in FORM_KINDS or not forms.get(x)]
        candidate = registry.invoke("knowledge.connections.discover_v041", ctx, {"anchor_ids": ids[:20], "depth": 2, "edge_budget": min(int(p.get("edge_budget", 1000)), 1000), "limit": 200})
        more_rows = ctx.store.db.execute("SELECT 1 FROM nodes WHERE rowid>? LIMIT 1", (after_rowid,)).fetchone() is not None
        cursor = {"after_rowid": after_rowid, "scan_complete": (not query or not more_rows), "resume_frontier": walk["resume_frontier"], "pages_seen": walk["pages"], "page_size": page_size}
        status = "PARTIAL_RESULT" if walk["truncated"] or more_rows else "PREREQUISITES_MISSING" if missing else "PARTIAL_RESULT"
        # Full form coverage is not semantic resolution. Preserve the unresolved request pending evidence review.
        cumulative = list(dict.fromkeys([*old_ids, *ids]))
        job_payload = {"schema_version": "uwg.v041.knowledge_gap.v1", "need_id": need_id, "query": query, "anchor_ids": anchors, "required_forms": required, "retrieved_record_ids": cumulative, "candidate_connection_ids": [stable_identifier("uwg-v041-connection-candidate", c["left_id"], c["right_id"], c["evidence_ids"]) for c in candidate["connection_candidates"]], "missing_forms": missing, "cursor": cursor, "semantic_question_resolved": False, "updated_at": utc_now(), "source_mode": "local_candidate_only"}
        job_id = str(p.get("job_id") or stable_identifier("uwg-v041-gap-job", need_id))
        ctx.store.save_job(job_id, status.lower(), job_payload)
        return {"need_id": need_id, "job_id": job_id, "retrieved_records": [{"id": x.get("id"), "kind": _kind(ctx, x.get("id")), "label": x.get("label") or x.get("title"), "epistemic_status": x.get("epistemic_status"), "provenance_ids": x.get("provenance_ids", [])} for x in matches], "candidate_connections": candidate["connection_candidates"], "missing_forms": missing, "resume_cursor": cursor, "business_status": status, "semantic_question_resolved": False, "acquisition_performed": False, "remote_access_attempted": False, "relation_asserted": False, "resumed_from_prior_cursor": prior is not None, "newly_scanned_rowid_after": after_rowid}

    if op == "phenomenon.reconstruct.multirepresentation_v041":
        rid = str(p.get("phenomenon_id", ""))
        depth, budget = p.get("depth", 2), p.get("edge_budget", 2000)
        g123 = registry.invoke("phenomenon.g1g2g3.reconstruct_v040", ctx, {"phenomenon_id": rid, "depth": depth, "edge_budget": budget})
        science = registry.invoke("science.world.chain.resolve_v040", ctx, {"record_id": rid, "depth": depth, "edge_budget": budget, "calculate": True})
        walk = _walk(ctx, [rid], depth, budget, 200)
        concepts = [x for x in walk["records"] if _kind(ctx, x["id"]) in CONCEPTUAL]
        explanations = []
        for concept in concepts[:20]:
            explanations.append(registry.invoke("concept.explanation.reconstruct.graph_v040", ctx, {"concept_id": concept["id"], "depth": 1, "edge_budget": min(int(budget), 500)}))
        root = _node(ctx, rid)
        missing = list(dict.fromkeys(list(g123.get("missing_parts", [])) + list(science.get("missing_parts", []))))
        result = {"phenomenon_id": rid, "world_structure": {"root": root, "records": walk["records"], "relations": walk["relations"]}, "G1_G2_G3": {k: g123.get(k) for k in ("G1", "G2", "G3", "relations", "missing_parts", "business_status")}, "conceptual_views": explanations, "science_view": science, "provenance_ids": _source_ids(walk["records"]), "missing_parts": missing, "business_status": _status(missing, walk["truncated"] or g123.get("truncated", False)), "observation_is_not_simulation": True, "scientific_validation_established": False}
        if p.get("persist") and root:
            digest = hashlib.sha256(_json({"phenomenon_id": rid, "records": walk["record_ids"], "relations": [x["id"] for x in walk["relations"]]}).encode()).hexdigest()
            bid = stable_identifier("uwg-v041-multirepresentation-phenomenon", rid, digest)
            ctx.store.put_node({"id": bid, "record_type": "v041_derived_multirepresentation_view", "root_id": rid, "source_record_ids": walk["record_ids"], "source_relation_ids": [x["id"] for x in walk["relations"]], "provenance_ids": result["provenance_ids"], "epistemic_status": "derived_structure", "business_status": result["business_status"], "missing_parts": missing, "asserted_facts_added": False, "created_at": utc_now()}, "knowledge_circulation_view_v041")
            result.update({"view_id": bid, "persisted": True, "asserted_facts_added": False})
        else:
            result.update({"persisted": False, "asserted_facts_added": False})
        return result

    if op == "representation.circulation.project_v041":
        rid = str(p.get("record_id", ""))
        views = p.get("views") or ["graph", "four_forms", "chronology", "hierarchy"]
        projected = registry.invoke("representation.forms.project.native_v040", ctx, {"record_id": rid, "depth": p.get("depth", 2), "edge_budget": p.get("edge_budget", 2000), "requested_views": views})
        compared = None
        if p.get("compare_to_id"):
            compared = registry.invoke("representation.crossform.compare.graph_v040", ctx, {"left_id": rid, "right_id": str(p["compare_to_id"]), "depth": p.get("depth", 1), "edge_budget": p.get("edge_budget", 1500)})
        missing = list(projected.get("missing_views", []))
        if compared and compared.get("truncated"):
            missing.append("comparison_scope_incomplete")
        return {"record_id": rid, "representations": projected.get("views", {}), "identity_map": projected.get("identity_map", {}), "comparison": compared, "losses": projected.get("losses", {}), "missing_parts": missing, "truncated": projected.get("truncated", False), "business_status": _status(missing, projected.get("truncated", False)), "reconstruction_from_snapshot_claimed": False}

    if op == "method.knowledge.circulation_v041":
        mid = str(p.get("method_id", ""))
        resolved = registry.invoke("method.applicability.resolve.graph_v040", ctx, {"method_id": mid, "domain": p.get("domain"), "phenomenon_id": p.get("phenomenon_id"), "context": p.get("context", {})})
        bundle = registry.invoke("path.accessible.bundle.resolve_v040", ctx, {"path_id": mid, "depth": p.get("depth", 2), "edge_budget": p.get("edge_budget", 1500)})
        refs = _walk(ctx, [mid], p.get("depth", 2), p.get("edge_budget", 1500), 200)
        methods = [x for x in refs["records"] if x.get("id") != mid and _kind(ctx, x["id"]) == "method"]
        missing = list(dict.fromkeys(resolved.get("missing_parts", []) + bundle.get("missing_parts", [])))
        return {"method": resolved.get("method"), "domains": resolved.get("domains", []), "conditions": resolved.get("prerequisites", []), "instruments": resolved.get("instruments", []), "applications": resolved.get("applications", []), "paths": bundle.get("resources", []), "accessible_knowledge": bundle.get("knowledge", []), "related_methods": methods, "applicability": resolved.get("applicability", "NOT_ESTABLISHED"), "missing_parts": missing, "truncated": refs["truncated"] or bundle.get("truncated", False), "provenance_ids": _source_ids(refs["records"]), "business_status": _status(missing, refs["truncated"] or bundle.get("truncated", False)), "method_execution_claimed": False}
    raise ValueError(f"No V0.41 implementation for {op}")


def install_universal_knowledge_circulation_v041(engine, registry):
    existing = {x["name"] for x in registry.descriptors()}
    for family, key, description in SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.41 operation {key}")
        inputs, outputs = FIELDS[key]
        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.41 inputs must be an object")
            return _run(_op, ctx, payload, registry)
        registry.register(CapabilityDescriptor(name=key, version="0.41", description=description, inputs=[f"field: {x}; handler validates conditional requirements" for x in inputs], outputs=[f"result: {x}" for x in outputs]), handler)
