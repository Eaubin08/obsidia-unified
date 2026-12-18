"""V0.33 reusable operators for source, document, concept, relation and world data.

This module extends the single UWG capability registry. It contains deterministic
operators over supplied or persisted records; it never fetches remotely and does
not promote lexical/structural matches to semantic truth.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import xml.etree.ElementTree as ET
from collections import defaultdict, deque
from datetime import datetime, timezone
from typing import Any

from .contracts import CapabilityDescriptor, stable_identifier, utc_now


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)


def _sha(value: Any) -> str:
    return hashlib.sha256(_json(value).encode("utf-8")).hexdigest()


def _obj(payload: dict, key: str, required: bool = True) -> dict:
    value = payload.get(key)
    if not isinstance(value, dict):
        if required:
            raise ValueError(f"{key} must be an object")
        return {}
    return value


def _arr(payload: dict, key: str, maximum: int = 1000, required: bool = True) -> list:
    value = payload.get(key)
    if value is None and not required:
        return []
    if not isinstance(value, list) or len(value) > maximum:
        raise ValueError(f"{key} must be an array of at most {maximum} items")
    return value


def _str(payload: dict, key: str, required: bool = True) -> str:
    value = payload.get(key)
    if value is None and not required:
        return ""
    if not isinstance(value, str) or (required and not value.strip()):
        raise ValueError(f"{key} must be a non-empty string")
    return value


def _node(ctx, record_id: str) -> tuple[str, dict]:
    kind = ctx.store.node_kind(record_id)
    value = ctx.store.get_node(record_id)
    if value is None or kind is None:
        raise ValueError(f"record does not exist in shared graph: {record_id}")
    return kind, value


def _persist(ctx, kind: str, payload: dict, namespace: str) -> dict:
    value = dict(payload)
    value.setdefault("id", stable_identifier(namespace, _sha(value)))
    value.setdefault("created_at", utc_now())
    ctx.store.put_node(value, kind)
    return value


def _tokens(text: str) -> list[str]:
    return re.findall(r"[\w]+(?:['’-][\w]+)*", text.casefold(), flags=re.UNICODE)


def _field(record: Any, path: str) -> Any:
    value = record
    for part in path.split("."):
        if isinstance(value, dict) and part in value:
            value = value[part]
        elif isinstance(value, list) and part.isdigit() and int(part) < len(value):
            value = value[int(part)]
        else:
            return None
    return value


def _records(ctx, ids: list[str]) -> list[dict]:
    result = []
    for record_id in ids:
        kind, record = _node(ctx, record_id)
        result.append({"id": record_id, "kind": kind, "record": record})
    return result


def _edges(ctx, record_id: str, limit: int = 1000) -> list[dict]:
    rows = ctx.store.db.execute(
        "SELECT payload FROM edges WHERE source=? OR target=? ORDER BY rowid LIMIT ?",
        (record_id, record_id, limit),
    ).fetchall()
    return [json.loads(row[0]) for row in rows]


def _edge(ctx, edge_id: str) -> dict | None:
    row = ctx.store.db.execute("SELECT payload FROM edges WHERE id=? LIMIT 1", (edge_id,)).fetchone()
    return json.loads(row[0]) if row else None


# Every entry below is a distinct callable operation with its own contract and
# implementation branch. The helper is shared; capability IDs are not aliases.
OPERATIONS: list[tuple[str, str, str, str, str]] = []


def _add(family: str, key: str, cap_id: str, description: str, inputs: str, outputs: str) -> None:
    OPERATIONS.append((family, key, cap_id, description, inputs + " | " + outputs))


# F01 — source connection and format exploitation (16 operations).
_add("F01", "format_detect", "source.format.detect_v033", "Detect a supplied resource format using content markers, media type and suffix; return competing signals.", "content, filename?, media_type?", "format candidates and detection basis")
_add("F01", "json_decode", "source.json.decode_v033", "Decode bounded JSON and report the produced root type and parse location on failure.", "text, byte_limit?", "decoded structured value")
_add("F01", "csv_decode", "source.csv.decode_v033", "Parse CSV or TSV while preserving column names, row order and cell strings.", "text, delimiter?", "headers, rows, malformed row report")
_add("F01", "xml_decode", "source.xml.decode_v033", "Parse XML into a namespace-aware tree and reject DTD/entity declarations.", "text, byte_limit?", "tree, namespaces, element paths")
_add("F01", "jsonl_decode", "source.jsonl.decode_v033", "Decode JSON Lines independently by line and retain line-indexed failures.", "text", "records and invalid line numbers")
_add("F01", "field_paths", "source.fields.discover_v033", "Enumerate observed nested paths and value-type distributions in structured records.", "records", "field path profile")
_add("F01", "schema_infer", "source.schema.infer_v033", "Infer a candidate field schema from records without assigning undocumented meanings.", "records", "candidate schema with observed coverage")
_add("F01", "schema_map", "source.schema.map_v033", "Apply an explicit source-to-target field map and preserve unmapped source fields.", "record, mapping", "mapped record and unmapped fields")
_add("F01", "schema_validate", "source.schema.validate_v033", "Validate records against declared required fields and types.", "records, schema", "per-record violations and validity")
_add("F01", "pages", "source.records.page_v033", "Page an ordered record array with a stable numeric cursor and bounded page size.", "records, offset, limit", "page, next offset, completion")
_add("F01", "snap_diff", "source.snapshots.diff_v033", "Compare two acquired structured snapshots by stable record key and field path.", "left, right, key_field", "added, removed and changed records")
_add("F01", "dup_groups", "source.records.duplicates_v033", "Group exact duplicate structured rows by canonical content hash.", "records, key_fields?", "exact duplicate groups only")
_add("F01", "access_qual", "source.access.qualify_v033", "Separate documented access conditions, internal reuse and redistribution permissions.", "source metadata", "permission dimensions with unknowns")
_add("F01", "cache_query", "source.cache.search_v033", "Search persisted source metadata by token overlap and optional domain without network access.", "query, domain?, limit?", "ranked cached source records")
_add("F01", "versions", "source.versions.compare_v033", "Compare acquired source versions and identify changed metadata/content digests.", "source_ids", "ordered version chain and differences")
_add("F01", "interpreted", "source.interpretation.coverage_v033", "Summarize persisted source interpretation coverage and unresolved technical paths.", "source_id", "coverage counts and unresolved paths")
_add("F01", "structured_consume", "source.structured.consume_v033", "Detect, parse and profile a supplied structured resource in one bounded pipeline without fetching or asserting domain meaning.", "content, filename?, media_type?", "format, parsed records, candidate schema and parse status")

# F02 — dynamic, versioned domain use (10 operations).
_add("F02", "domain_type", "domain.type.register_v033", "Register a versioned domain record type with required and optional properties.", "schema_id, type_name, properties", "persisted type contract")
_add("F02", "domain_validate", "domain.record.validate_v033", "Validate an instance against a declared domain type, retaining unrecognized values.", "schema_id, type_name, record", "errors, unknown fields, validity")
_add("F02", "domain_constraint", "domain.constraint.evaluate_v033", "Evaluate a bounded declarative constraint vocabulary over an instance.", "record, constraints", "constraint outcomes without code execution")
_add("F02", "domain_membership", "domain.membership.propose_v033", "Propose simultaneous domain memberships from explicit evidence or declared record context.", "record_id, domain_ids", "candidate memberships and missing evidence")
_add("F02", "domain_memberships", "domain.membership.list_v033", "List persisted explicit domain memberships for a graph record.", "record_id", "membership records")
_add("F02", "domain_unknown", "domain.unknown_fields.list_v033", "Identify fields that a declared domain schema does not interpret.", "record, schema", "unknown field paths preserved")
_add("F02", "domain_schema_compat", "domain.schema.compatibility_v033", "Compare type, property and relation contracts across versioned schemas.", "schema_ids", "compatible, conditional and incompatible paths")
_add("F02", "domain_required", "domain.schema.requirements_v033", "Compute required property coverage for a domain schema instance.", "schema, record", "satisfied and missing requirements")
_add("F02", "domain_relation", "domain.relation.validate_v033", "Check relation endpoints and declared relation target constraints.", "schema_id, relation_name, subject, object", "validation status and violations")
_add("F02", "domain_projection", "domain.record.project_v033", "Project a record into the union of explicitly declared domain views without merging meanings.", "record_id, schema_ids", "per-domain views and uncovered fields")

# F03 — document structure, extraction and retrieval (11 operations).
_add("F03", "doc_headings", "document.headings.extract_v033", "Extract Markdown heading spans and nesting while preserving source character offsets.", "text", "heading tree with source spans")
_add("F03", "doc_sections", "document.sections.segment_v033", "Segment text by supplied section spans or extracted headings, retaining unassigned text.", "text, sections?", "segments and coverage")
_add("F03", "doc_hierarchy", "document.sections.hierarchy_v033", "Validate section parentage and produce an ordered section tree.", "sections", "hierarchy and orphan report")
_add("F03", "doc_crossrefs", "document.crossrefs.extract_v033", "Extract explicit internal section and figure references from supplied text.", "text, known_ids?", "resolved and unresolved cross references")
_add("F03", "doc_citations", "document.citations.extract_v033", "Extract citation-shaped references without treating them as verified bibliographic records.", "text", "citation strings and source spans")
_add("F03", "doc_tables", "document.tables.extract_v033", "Extract simple Markdown tables into rectangular rows and report ragged rows.", "text", "tables with source spans")
_add("F03", "doc_equations", "document.equations.locate_v033", "Locate delimited math expressions and record their exact text spans.", "text", "equation spans, not evaluated results")
_add("F03", "doc_dependencies", "document.dependencies.infer_v033", "Build candidate concept dependencies from explicit prerequisite phrases and supplied concept IDs.", "text, concept map", "source-linked candidate dependencies")
_add("F03", "doc_summary", "document.summary.multiscale_v033", "Build extractive summaries at requested granularities from supplied segments.", "segments, levels", "referenced summaries and coverage")
_add("F03", "doc_scope", "document.scope.report_v033", "Report which source spans were processed, skipped or truncated.", "text, processed_spans", "auditable coverage report")
_add("F03", "doc_reverse", "document.concept.reverse_search_v033", "Search persisted document segments by concept ID or explicit term and return source spans.", "query, limit?", "matching segments and provenance")
_add("F03", "doc_comprehend", "document.comprehend.source_v033", "Run the existing source-linked segmentation and comprehension consumers on authorized transient content.", "retrieved source_id, text, domain?", "typed fragments, source-linked concepts/propositions and coverage")
_add("F03", "doc_sections_comprehend", "document.comprehend.sections_v033", "Segment a retrieved document and run source-linked comprehension per section with separate coverage.", "retrieved source_id, text, domain?", "per-section candidate results and coverage")
_add("F03", "doc_citation_resolve", "document.citations.resolve_cached_v033", "Resolve extracted citation candidates against persisted source metadata by exact title/year tokens.", "text, limit?", "resolved candidates and unresolved citations")

# F05 — rich, contextual concepts (14 operations).
_add("F05", "concept_validate", "concept.definition.validate_v033", "Assess whether a definition record contains scoped meaning, properties, conditions and provenance.", "definition", "field coverage and missing elements")
_add("F05", "concept_property_roles", "concept.properties.classify_v033", "Classify explicitly supplied concept properties by declared roles; unknown roles remain unclassified.", "properties", "role-grouped properties")
_add("F05", "concept_requirements", "concept.requirements.check_v033", "Evaluate declared necessary properties against a contextual instance.", "concept, instance", "necessary property outcomes")
_add("F05", "concept_constituents", "concept.constituents.compare_v033", "Compare explicit constituent lists while distinguishing order, identity and missing data.", "left, right", "shared and differing constituents")
_add("F05", "concept_context", "concept.context.partition_v033", "Partition definitions by domain, time, language and reference frame without merging them.", "definitions", "context groups and conflicts")
_add("F05", "concept_homonyms", "concept.homonyms.group_v033", "Group records with equal labels but report context and definition divergence.", "concept_ids", "homonym candidates")
_add("F05", "concept_senses", "concept.senses.enumerate_v033", "Enumerate persisted contextual definitions as distinct senses for a concept label.", "concept_ids", "sense set with provenance")
_add("F05", "concept_generalize", "concept.generalization.compare_v033", "Check explicit property inclusion for a directional generalization candidate.", "specific, general", "candidate direction and counterconditions")
_add("F05", "concept_specialize", "concept.specialization.propose_v033", "Construct a specialization candidate by adding explicitly declared distinguishing conditions.", "concept, conditions", "candidate definition delta")
_add("F05", "concept_diff", "concept.definition.diff_v033", "Compute path-level changes between two definitions.", "left, right", "added, removed and changed fields")
_add("F05", "concept_dependencies", "concept.dependencies.closure_v033", "Traverse explicit concept dependency relations with cycle-safe bounded closure.", "concept_id, depth?", "dependency graph and unresolved edges")
_add("F05", "concept_examples", "concept.examples.coverage_v033", "Compare examples and counterexamples against declared defining properties.", "concept, examples", "property coverage and unassessed examples")
_add("F05", "concept_counterexample", "concept.counterexample.assess_v033", "Identify which explicitly declared defining conditions a counterexample violates.", "concept, case", "condition-level conflict report")
_add("F05", "concept_revise", "concept.definition.revise_candidate_v033", "Create an append-only definition revision linked to its previous version and evidence.", "concept_id, changes, evidence_ids", "persisted revision candidate")
_add("F05", "concept_characterize", "concept.characterize.persisted_v033", "Run the existing evidence-backed concept characterization and return its open dimensions.", "concept_id", "native characterization result")
_add("F05", "concept_extract", "concept.extract.from_source_v033", "Extract source-linked concept candidates by invoking UWG comprehension on retrieved transient text.", "retrieved source_id, text, domain?", "created concept/proposition candidate IDs and source coverage")

# F06 — relation algebra and graph navigation (14 operations).
_add("F06", "rel_validate", "relation.record.validate_v033", "Validate relation endpoints, predicate, epistemic status and provenance fields.", "relation", "field validation report")
_add("F06", "rel_inverse", "relation.inverse.view_v033", "Return the inverse traversal view of a directed edge without asserting a reciprocal world relation.", "relation_id", "navigation view with direction preserved")
_add("F06", "rel_adjacency", "relation.adjacency.build_v033", "Build a bounded adjacency index with direction and predicate preserved.", "record_ids", "directed adjacency index")
_add("F06", "rel_path", "relation.path.search_v033", "Search shortest bounded directed paths using persisted edges and an optional predicate allowlist.", "source_id, target_id, depth?", "paths with edge IDs")
_add("F06", "rel_reverse_path", "relation.path.reverse_search_v033", "Search directed paths ending at a target, preserving original edge orientation.", "target_id, depth?", "incoming paths")
_add("F06", "rel_compat", "relation.compatibility.evaluate_v033", "Compare relation declarations for endpoint and condition compatibility.", "relations", "compatible pairs and conditions")
_add("F06", "rel_compose", "relation.compose.execute_v033", "Execute an explicitly permitted two-edge composition rule and persist only a candidate relation.", "edge_ids, rule", "composed candidate with lineage")
_add("F06", "rel_conditions", "relation.conditions.evaluate_v033", "Compare relation preconditions against an explicit context using exact declared values.", "relation, context", "satisfied, missing and conflicting conditions")
_add("F06", "rel_temporal", "relation.temporal.order_v033", "Order records only when their explicit temporal intervals are comparable.", "left, right", "temporal relation or UNKNOWN")
_add("F06", "rel_partwhole", "relation.part_whole.validate_v033", "Check explicit part-whole declarations for self-loops and contradictory containment paths.", "edges", "validation findings without edge deletion")
_add("F06", "rel_reciprocity", "relation.reciprocity.assess_v033", "Assess whether a reverse edge is explicitly present and classify reciprocal evidence.", "relation_id", "reverse-edge status, no inferred symmetry")
_add("F06", "rel_cycles", "relation.cycles.classify_v033", "Find bounded directed cycles and classify them as graph structure without treating them as errors.", "record_ids, depth?", "cycle paths and predicates")
_add("F06", "rel_invariants", "relation.invariants.compare_v033", "Compare edge-label and degree invariants of two supplied subgraphs.", "left_ids, right_ids", "structural invariant comparison")
_add("F06", "rel_evidence", "relation.evidence.qualify_v033", "Resolve evidence and provenance references for a relation and report missing references.", "relation", "evidence qualification report")
_add("F06", "rel_extract_source", "relation.extract.from_source_v033", "Extract source-linked relation candidates through the existing comprehension consumer and return their graph relations.", "retrieved source_id, text, domain?", "relation candidate IDs and provenance")

# F07 — world states, phenomena, systems and interactions (13 operations).
_add("F07", "state_validate", "world.state.validate_v033", "Validate a state representation has typed variables, context and temporal role fields.", "state", "state completeness report")
_add("F07", "state_compare", "world.state.compare_v033", "Compare two states across shared variables while retaining unit and context mismatches.", "left, right", "shared and non-comparable variables")
_add("F07", "state_delta", "world.state.delta.compute_v033", "Compute a variable-level delta between compatible state records.", "left, right", "typed state delta")
_add("F07", "transition_validate", "world.transition.validate_v033", "Check transition source/target state references, conditions and declared transformation.", "transition", "transition validation")
_add("F07", "transition_project", "world.transition.project_v033", "Apply explicitly supplied assignments to a copied state and report untouched variables.", "state, assignments, conditions", "projected state, no observation claim")
_add("F07", "phenomenon_decompose", "world.phenomenon.decompose_v033", "Decompose a phenomenon using supplied component and interaction records and validate references.", "phenomenon_id, components", "component graph with unresolved references")
_add("F07", "system_compose", "world.system.compose_v033", "Compose referenced subsystems and their declared interfaces into a system projection.", "subsystem_ids", "system representation and unconnected ports")
_add("F07", "system_interfaces", "world.system.interfaces.compare_v033", "Compare declared input/output ports between systems without inferring physical compatibility.", "left, right", "matching and incompatible ports")
_add("F07", "interaction_record", "world.interaction.record_v033", "Record a sourced or candidate interaction with participants, roles and conditions.", "participants, interaction, evidence?", "persisted interaction record")
_add("F07", "feedback_classify", "world.feedback.classify_v033", "Classify a feedback loop from explicitly directed influence edges and mark loop closure.", "edge_ids", "feedback topology classification")
_add("F07", "observation_attach", "world.observation.attach_state_v033", "Link an existing observation to an explicit state and retain measurement context.", "observation_id, state_id", "sourced attachment relation")
_add("F07", "world_describe", "world.object.describe_v033", "Build a typed world-object view from a persisted record and its direct relations.", "record_id", "object, properties and relation view")
_add("F07", "property_compare", "world.properties.compare_v033", "Compare typed property values with exact unit and context compatibility checks.", "left, right, property_paths", "comparable and unresolved property values")
_add("F07", "state_from_observation", "world.state.from_observation_v033", "Construct a measured state from fields explicitly present in an existing observation record.", "observation_id, frame_id?", "persisted state with measurement provenance and no inferred variables")
_add("F07", "transition_from_states", "world.transition.from_states_v033", "Compute and persist a descriptive transition candidate from two compatible persisted states.", "source_state_id, target_state_id", "variable deltas, unmet conditions and non-causal transition status")

# F08 — actual reusable transformations (8 operations).
_add("F08", "field_project", "representation.fields.project_v033", "Create a selected-field projection and record omitted fields as information loss.", "record, field_paths", "projected record and loss list")
_add("F08", "edges_reify", "representation.edges.reify_v033", "Convert directed edge records into first-class relation rows with endpoint roles.", "edges", "reified relation nodes")
_add("F08", "loss_assess", "representation.loss.assess_v033", "Compare a source and transformed representation by field-path coverage.", "source, transformed", "retained, changed and lost paths")
_add("F08", "transform_compose", "representation.transforms.compose_v033", "Execute a sequence of declared field mappings over a record and detect mapping conflicts.", "record, transformations", "transformed record and conflict report")
_add("F08", "transform_compare", "representation.transforms.compare_v033", "Compare two transformations by input, output, mapping and declared invariants.", "left, right", "structural compatibility report")
_add("F08", "representation_expand", "representation.expand.references_v033", "Expand explicit reference fields from persisted graph records with a strict depth and record budget.", "record, reference_paths, depth?", "expanded graph with unresolved references")
_add("F08", "representation_filter", "representation.records.filter_v033", "Filter records by exact typed field predicates and return included/excluded IDs.", "records, predicates", "filtered set and predicate outcomes")
_add("F08", "representation_jsonld", "representation.jsonld.project_v033", "Project records into JSON-LD using caller-declared context terms and preserve unmapped properties.", "records, context", "JSON-LD projection, semantic completeness unknown")

# F14/F17 — path and reusable-patrimony consumers (4 operations).
_add("F14", "path_reuse", "paths.reuse.find_v033", "Find stored research paths linked to a source, concept or question without executing them.", "query, target_id?", "ranked path records and requirements")
_add("F14", "path_coverage", "paths.coverage.assess_v033", "Assess whether a stored path has source, operation, outcome and verification references.", "path_id", "path coverage and missing steps")
_add("F17", "patrimony_bundle", "patrimony.bundle.build_v033", "Build a bounded reusable bundle of records and their exact graph dependencies.", "record_ids, depth?", "bundle with external references")
_add("F17", "patrimony_restore", "patrimony.bundle.restore_v033", "Restore bundle records only when absent and verify content hashes before persistence.", "bundle", "restored, already present and conflict IDs")
_add("F02", "domain_ingest", "domain.record.ingest_v033", "Validate and persist an instance with its declared schema version while retaining all unknown fields.", "schema_id, type_name, record", "persisted domain instance or validation refusal")

assert len(OPERATIONS) == 100, f"expected 100 distinct operations, got {len(OPERATIONS)}"


def _dispatch(key: str, ctx, p: dict, registry=None) -> dict:
    # F01 source operators.
    if key == "format_detect":
        raw = p.get("content", "")
        if not isinstance(raw, (str, bytes)): raise ValueError("content must be text or bytes")
        data = raw.encode() if isinstance(raw, str) else raw
        if len(data) > int(p.get("byte_limit", 2_000_000)): raise ValueError("content exceeds byte_limit")
        sample = data[:4096].lstrip(); name = str(p.get("filename", "")).casefold(); media = str(p.get("media_type", "")).casefold()
        candidates = []
        rules = [(sample.startswith((b"{", b"[")) or "json" in media or name.endswith((".json", ".jsonld")), "json"),
                 ("text/csv" in media or name.endswith(".csv"), "csv"),
                 ("tab-separated" in media or name.endswith(".tsv"), "tsv"),
                 (sample.startswith(b"<") or "xml" in media or name.endswith((".xml", ".rdf")), "xml"),
                 ("text/html" in media or name.endswith((".html", ".htm")), "html"),
                 ("ndjson" in media or name.endswith((".jsonl", ".ndjson")), "jsonl")]
        candidates = [fmt for yes, fmt in rules if yes]
        if not candidates: candidates = ["text"]
        return {"formats": candidates, "primary_candidate": candidates[0], "basis": {"filename": name or None, "media_type": media or None, "content_prefix_inspected": bool(sample)}, "semantic_interpretation": "not_performed"}
    if key in {"json_decode", "csv_decode", "xml_decode", "jsonl_decode"}:
        text = _str(p, "text"); limit = int(p.get("byte_limit", 2_000_000))
        if len(text.encode("utf-8")) > limit: raise ValueError("text exceeds byte_limit")
        if key == "json_decode":
            try: value = json.loads(text)
            except json.JSONDecodeError as exc: return {"status": "INVALID", "line": exc.lineno, "column": exc.colno, "message": exc.msg}
            return {"status": "PARSED", "root_type": type(value).__name__, "value": value}
        if key == "csv_decode":
            delim = p.get("delimiter", "\t" if "\t" in text.splitlines()[0] else ",")
            if delim not in {",", "\t", ";", "|"}: raise ValueError("unsupported delimiter")
            rows = list(csv.reader(io.StringIO(text), delimiter=delim)); headers = rows[0] if rows else []
            values = [row for row in rows[1:] if len(row) == len(headers)]
            return {"status": "PARSED", "headers": headers, "rows": [dict(zip(headers, row)) for row in values], "ragged_rows": [i + 2 for i, row in enumerate(rows[1:]) if len(row) != len(headers)], "cells_remain_strings": True}
        if key == "jsonl_decode":
            records, errors = [], []
            for line_no, line in enumerate(text.splitlines(), 1):
                if not line.strip(): continue
                try: records.append({"line": line_no, "value": json.loads(line)})
                except json.JSONDecodeError as exc: errors.append({"line": line_no, "column": exc.colno, "error": exc.msg})
            return {"status": "PARTIAL" if errors else "PARSED", "records": records, "errors": errors}
        if re.search(r"<!\s*(DOCTYPE|ENTITY)", text, flags=re.I): raise ValueError("DTD and entity declarations are not accepted")
        try: root = ET.fromstring(text)
        except ET.ParseError as exc: return {"status": "INVALID", "error": str(exc)}
        paths = []
        def walk(element, path):
            tag = element.tag; new = f"{path}/{tag}"
            paths.append(new)
            return {"tag": tag, "attributes": dict(element.attrib), "text": element.text or "", "children": [walk(child, new) for child in list(element)]}
        tree = walk(root, "")
        namespaces = sorted(set(re.findall(r"\{([^}]+)\}", " ".join(paths))))
        return {"status": "PARSED", "tree": tree, "element_paths": paths, "namespaces": namespaces}
    if key == "field_paths":
        records = _arr(p, "records", 5000); profile = defaultdict(lambda: {"count": 0, "types": defaultdict(int)})
        def visit(value, prefix=""):
            if isinstance(value, dict):
                for k, v in value.items(): visit(v, f"{prefix}.{k}" if prefix else str(k))
            elif isinstance(value, list):
                profile[prefix]["count"] += 1; profile[prefix]["types"]["array"] += 1
                for v in value[:10]: visit(v, prefix + "[]")
            else:
                cell = profile[prefix]; cell["count"] += 1; cell["types"][type(value).__name__] += 1
        for row in records: visit(row)
        return {"fields": {k: {"count": v["count"], "types": dict(v["types"])} for k, v in sorted(profile.items())}}
    if key == "schema_infer":
        rows = _arr(p, "records", 5000); profile = defaultdict(lambda: {"seen": 0, "types": defaultdict(int), "nulls": 0})
        for row in rows:
            if not isinstance(row, dict): continue
            for path, value in row.items():
                item = profile[str(path)]; item["seen"] += 1
                if value is None: item["nulls"] += 1
                else: item["types"][type(value).__name__] += 1
        fields = [{"name": k, "observed_types": dict(v["types"]), "presence": v["seen"] / max(1, len(rows)), "null_count": v["nulls"], "meaning": "unknown"} for k, v in sorted(profile.items())]
        return {"schema_status": "CANDIDATE", "record_count": len(rows), "fields": fields, "required_fields_inferred": False}
    if key == "schema_map":
        row = _obj(p, "record"); mapping = _obj(p, "mapping"); result, used = {}, set()
        for source, target in mapping.items():
            val = _field(row, str(source))
            if val is not None: result[str(target)] = val; used.add(str(source).split(".")[0])
        return {"mapped": result, "unmapped_source_fields": {k: v for k, v in row.items() if k not in used}, "mapping_was_explicit": True}
    if key == "schema_validate":
        rows = _arr(p, "records", 1000); schema = _obj(p, "schema"); required = set(schema.get("required", [])); props = schema.get("properties", {})
        results = []
        for i, row in enumerate(rows):
            issues = []
            if not isinstance(row, dict): issues.append("record_not_object")
            else:
                issues.extend(f"missing:{name}" for name in sorted(required - row.keys()))
                for name, spec in props.items():
                    if name in row and isinstance(spec, dict) and spec.get("type"):
                        allowed = {"string": str, "integer": int, "number": (int, float), "boolean": bool, "object": dict, "array": list}.get(spec["type"])
                        if allowed and (isinstance(row[name], bool) and spec["type"] == "number" or not isinstance(row[name], allowed)): issues.append(f"type:{name}:{spec['type']}")
            results.append({"index": i, "valid": not issues, "issues": issues})
        return {"records": results, "valid_count": sum(x["valid"] for x in results), "total": len(results)}
    if key == "pages":
        rows = _arr(p, "records", 100000); off = max(0, int(p.get("offset", 0))); size = max(1, min(500, int(p.get("limit", 100))))
        page = rows[off:off + size]; nxt = off + len(page)
        return {"records": page, "offset": off, "next_offset": nxt if nxt < len(rows) else None, "complete": nxt >= len(rows), "total": len(rows)}
    if key == "snap_diff":
        left, right = _arr(p, "left", 10000), _arr(p, "right", 10000); field = str(p.get("key_field", "id"))
        lmap = {str(r[field]): r for r in left if isinstance(r, dict) and field in r}; rmap = {str(r[field]): r for r in right if isinstance(r, dict) and field in r}
        changed = []
        for rid in sorted(lmap.keys() & rmap.keys()):
            if lmap[rid] != rmap[rid]:
                paths = sorted(k for k in lmap[rid].keys() | rmap[rid].keys() if lmap[rid].get(k) != rmap[rid].get(k))
                changed.append({"key": rid, "changed_fields": paths})
        return {"added": [rmap[k] for k in sorted(rmap.keys() - lmap.keys())], "removed": [lmap[k] for k in sorted(lmap.keys() - rmap.keys())], "changed": changed}
    if key == "dup_groups":
        rows = _arr(p, "records", 10000); excluded = set(p.get("key_fields", [])); groups = defaultdict(list)
        for i, row in enumerate(rows):
            comparable = {k: v for k, v in row.items() if k not in excluded} if isinstance(row, dict) else row
            groups[_sha(comparable)].append(i)
        return {"exact_duplicate_groups": [{"sha256": h, "indexes": ix} for h, ix in groups.items() if len(ix) > 1], "similarity_inferred": False}
    if key == "access_qual":
        s = _obj(p, "source"); meta = s.get("metadata", {}) if isinstance(s.get("metadata"), dict) else {}; policy = meta.get("source_policy", {}) if isinstance(meta.get("source_policy"), dict) else {}; conditions=s.get("access_conditions",{}) if isinstance(s.get("access_conditions"),dict) else {}
        return {"consultation": s.get("allowed", "UNKNOWN"), "retrieval_status": s.get("status", "UNKNOWN"), "internal_reuse": policy.get("internal_reuse_allowed",conditions.get("internal_reuse_allowed","UNKNOWN")), "retention": policy.get("retention_allowed",conditions.get("retention_allowed","UNKNOWN")), "redistribution": policy.get("redistribution_allowed",conditions.get("redistribution_allowed","UNKNOWN")), "permissions_conflated": False}
    if key == "cache_query":
        q = set(_tokens(_str(p, "query"))); domain = str(p.get("domain", "")).casefold(); limit = max(1, min(100, int(p.get("limit", 20))))
        rows = ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='source' ORDER BY updated_at DESC LIMIT 10000").fetchall(); found = []
        for row in rows:
            s = json.loads(row[0]); label = " ".join(str(s.get(k, "")) for k in ("title", "name", "uri", "domain")); toks = set(_tokens(label)); overlap = len(q & toks) / max(1, len(q))
            if overlap or domain and str(s.get("domain", "")).casefold() == domain: found.append({"source": s, "token_match": overlap, "domain_match": bool(domain and str(s.get("domain", "")).casefold() == domain)})
        found.sort(key=lambda x: (x["domain_match"], x["token_match"]), reverse=True)
        return {"cached_sources": found[:limit], "network_request_performed": False, "ranking_is_semantic": False}
    if key == "versions":
        ids = _arr(p, "source_ids", 200); rows = [_node(ctx, rid)[1] for rid in ids]; rows.sort(key=lambda x: (str(x.get("version", "")), str(x.get("retrieved_at", ""))))
        def digest_info(source):
            digest = source.get("content_sha256") or source.get("content_hash")
            return digest, "content_hash" if digest else "metadata_only"
        return {"versions": [{"id": x["id"], "version": x.get("version"), "retrieved_at": x.get("retrieved_at"), "digest": digest_info(x)[0] or _sha(x.get("metadata", {})), "digest_basis": digest_info(x)[1]} for x in rows], "change_comparison": [{"left": a["id"], "right": b["id"], "digest_changed": (digest_info(a)[0] or _sha(a.get("metadata", {}))) != (digest_info(b)[0] or _sha(b.get("metadata", {}))), "comparison_basis": "content_hash" if digest_info(a)[0] and digest_info(b)[0] else "metadata_only_or_mixed"} for a, b in zip(rows, rows[1:])]}
    if key == "interpreted":
        sid = _str(p, "source_id"); _node(ctx, sid)
        rows = ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='source_interpretation' ORDER BY rowid DESC LIMIT 5000").fetchall(); matches = [json.loads(r[0]) for r in rows if json.loads(r[0]).get("source_id") == sid]
        return {"source_id": sid, "interpretation_count": len(matches), "statuses": sorted({x.get("status", "unknown") for x in matches}), "unresolved_paths": sorted({path for x in matches for path in x.get("unresolved_paths", [])}), "content_comprehension_claimed": False}
    if key == "structured_consume":
        detection = _dispatch("format_detect", ctx, p); fmt = detection["primary_candidate"]; text = p.get("content", "")
        if isinstance(text, bytes): text = text.decode("utf-8", errors="replace")
        decode_key = {"json": "json_decode", "csv": "csv_decode", "tsv": "csv_decode", "xml": "xml_decode", "jsonl": "jsonl_decode"}.get(fmt)
        if not decode_key: return {"status": "FORMAT_RECOGNIZED_PARSE_NOT_AVAILABLE", "detection": detection, "records": [], "schema": None}
        decoded = _dispatch(decode_key, ctx, {"text": text, "delimiter": "\t" if fmt == "tsv" else p.get("delimiter", ",")})
        if decoded.get("status") not in {"PARSED", "PARTIAL"}: return {"status": decoded.get("status", "INVALID"), "detection": detection, "parse": decoded, "schema": None}
        value = decoded.get("value")
        records = decoded.get("rows", [x["value"] for x in decoded.get("records", [])])
        if isinstance(value, list): records = value
        elif isinstance(value, dict): records = [value]
        schema = _dispatch("schema_infer", ctx, {"records": records}) if records and all(isinstance(x, dict) for x in records) else None
        return {"status": "STRUCTURED_CONTENT_CONSUMED", "detection": detection, "parse": decoded, "candidate_schema": schema, "record_count": len(records), "semantic_domain_assignment": "not_performed", "remote_fetch_performed": False}

    # F02 domain operations.
    if key == "domain_type":
        schema_id = _str(p, "schema_id"); schema = _node(ctx, schema_id)[1]; name = _str(p, "type_name"); props = _obj(p, "properties")
        types = schema.setdefault("types", {}); types[name] = {"properties": props, "created_at": utc_now()}; ctx.store.put_node(schema, "domain_schema_v032")
        return {"schema_id": schema_id, "type_name": name, "type": types[name]}
    if key == "domain_validate":
        schema = _node(ctx, _str(p, "schema_id"))[1]; name = _str(p, "type_name"); typ = schema.get("types", {}).get(name)
        if not typ: return {"status": "BLOCKED", "reason": "type_not_declared"}
        rec = _obj(p, "record"); props = typ.get("properties", {}); missing = [k for k, v in props.items() if isinstance(v, dict) and v.get("required") and k not in rec]
        unknown = sorted(rec.keys() - props.keys()); bad = []
        for k, v in rec.items():
            spec = props.get(k, {}); expected = spec.get("type", spec.get("value_type")) if isinstance(spec, dict) else None
            accepted = {"string": str, "str": str, "integer": int, "int": int, "number": (int, float), "float": (int, float), "boolean": bool, "bool": bool, "object": dict, "array": list}.get(expected)
            if expected and accepted and (isinstance(v, bool) and expected in {"number", "float", "integer", "int"} or not isinstance(v, accepted)): bad.append({"field": k, "expected": expected, "actual": type(v).__name__})
        return {"status": "VALID" if not missing and not bad else "INVALID", "missing": missing, "type_errors": bad, "unknown_fields_retained": unknown}
    if key == "domain_constraint":
        record = _obj(p, "record"); constraints = _arr(p, "constraints", 500); results = []
        for c in constraints:
            if not isinstance(c, dict) or c.get("op") not in {"eq", "ne", "exists", "in", "gte", "lte", "contains"}: results.append({"constraint": c, "status": "UNSUPPORTED"}); continue
            val = _field(record, str(c.get("path", ""))); op, expected = c["op"], c.get("value")
            try:
                ok = {"eq": lambda: val == expected, "ne": lambda: val != expected, "exists": lambda: val is not None, "in": lambda: val in expected, "gte": lambda: val is not None and val >= expected, "lte": lambda: val is not None and val <= expected, "contains": lambda: expected in val}[op]()
                results.append({"constraint": c, "status": "PASS" if ok else "FAIL", "actual": val})
            except (TypeError, ValueError): results.append({"constraint": c, "status": "INCOMPARABLE", "actual": val})
        return {"results": results, "code_execution": False}
    if key == "domain_membership":
        rid = _str(p, "record_id"); _, rec = _node(ctx, rid); domains = _arr(p, "domain_ids", 100); out = []
        for did in domains:
            _, schema = _node(ctx, str(did)); evidence = rec.get("domain") == schema.get("domain") or schema.get("domain") in rec.get("domains", [])
            out.append({"domain_schema_id": did, "domain": schema.get("domain"), "basis": "explicit_record_field" if evidence else "no_explicit_basis", "status": "candidate" if evidence else "unknown"})
        return {"record_id": rid, "memberships": out, "exclusive_domain_assumed": False}
    if key == "domain_memberships":
        rid = _str(p, "record_id"); _node(ctx, rid); rows = ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='domain_membership_v033' ORDER BY rowid DESC LIMIT 5000").fetchall(); vals = [json.loads(x[0]) for x in rows if json.loads(x[0]).get("record_id") == rid]
        return {"record_id": rid, "memberships": vals}
    if key == "domain_unknown":
        rec, schema = _obj(p, "record"), _obj(p, "schema"); known = set((schema.get("properties") or {}).keys()); paths = sorted(k for k in rec if k not in known)
        return {"unknown_field_paths": paths, "values_discarded": False}
    if key == "domain_schema_compat":
        ids = _arr(p, "schema_ids", 100); schemas = [_node(ctx, x)[1] for x in ids]; out = []
        for i, a in enumerate(schemas):
            for b in schemas[i + 1:]:
                ap = {x["name"]: x.get("value_type") for x in a.get("properties", [])}; bp = {x["name"]: x.get("value_type") for x in b.get("properties", [])}
                common = ap.keys() & bp.keys(); out.append({"left": a["id"], "right": b["id"], "shared_properties": sorted(common), "type_conflicts": sorted(k for k in common if ap[k] != bp[k]), "left_only": sorted(ap.keys() - bp.keys()), "right_only": sorted(bp.keys() - ap.keys()), "automatic_merge": False})
                ar={x["name"]:x.get("target_type") for x in a.get("relations",[])}; br={x["name"]:x.get("target_type") for x in b.get("relations",[])}
                out[-1].update({"shared_relations":sorted(ar.keys()&br.keys()),"relation_target_conflicts":sorted(k for k in ar.keys()&br.keys() if ar[k]!=br[k]),"left_only_relations":sorted(ar.keys()-br.keys()),"right_only_relations":sorted(br.keys()-ar.keys())})
                at=a.get("types",{}); bt=b.get("types",{}); out[-1].update({"shared_record_types":sorted(at.keys()&bt.keys()),"record_type_conflicts":sorted(k for k in at.keys()&bt.keys() if at[k]!=bt[k])})
        return {"comparisons": out}
    if key == "domain_required":
        schema, record = _obj(p, "schema"), _obj(p, "record"); required = [x["name"] for x in schema.get("properties", []) if x.get("required")]
        return {"required": required, "present": [x for x in required if x in record], "missing": [x for x in required if x not in record], "coverage": sum(x in record for x in required) / max(1, len(required))}
    if key == "domain_relation":
        schema = _node(ctx, _str(p, "schema_id"))[1]; name = _str(p, "relation_name"); spec = next((x for x in schema.get("relations", []) if x.get("name") == name), None)
        if not spec: return {"status": "BLOCKED", "reason": "relation_not_declared"}
        left, right = _obj(p, "subject"), _obj(p, "object"); expected = spec.get("target_type")
        return {"status": "VALID" if not expected or right.get("record_type") == expected else "INCOMPATIBLE", "subject_id": left.get("id"), "object_id": right.get("id"), "expected_target_type": expected, "actual_target_type": right.get("record_type")}
    if key == "domain_projection":
        rid = _str(p, "record_id"); _, rec = _node(ctx, rid); ids = _arr(p, "schema_ids", 50); views = []
        for sid in ids:
            schema = _node(ctx, sid)[1]; props = {x["name"] for x in schema.get("properties", [])}; views.append({"schema_id": sid, "domain": schema.get("domain"), "fields": {k: rec[k] for k in props if k in rec}, "uncovered_fields": sorted(rec.keys() - props)})
        return {"record_id": rid, "views": views, "views_are_semantically_equivalent": "UNKNOWN"}
    if key == "domain_ingest":
        sid = _str(p, "schema_id"); schema = _node(ctx, sid)[1]; name = _str(p, "type_name"); record = _obj(p, "record")
        typ = schema.get("types", {}).get(name)
        if not typ: return {"status": "BLOCKED", "reason": "type_not_declared", "instance_persisted": False}
        check = _dispatch("domain_validate", ctx, {"schema_id": sid, "type_name": name, "record": record})
        if check["status"] != "VALID": return {"status": "BLOCKED", "validation": check, "instance_persisted": False}
        result = {"record_type": "domain_instance_v033", "domain": schema.get("domain"), "schema_id": sid, "schema_version": schema.get("version"), "type_name": name, "record": record, "unknown_fields_retained": True, "epistemic_status": "instance_recorded_not_fact_verified"}
        return {"status": "PERSISTED", "instance": _persist(ctx,"domain_instance_v033",result,"uwg.v033.domain-instance")}

    # F03 document operations.
    if key == "doc_headings":
        text = _str(p, "text"); rows = []
        for m in re.finditer(r"(?m)^(#{1,6})\s+(.+?)\s*#*\s*$", text): rows.append({"level": len(m.group(1)), "title": m.group(2), "start": m.start(), "end": m.end()})
        stack, tree = [], []
        for row in rows:
            node = {**row, "children": []}
            while stack and stack[-1]["level"] >= row["level"]: stack.pop()
            (stack[-1]["children"] if stack else tree).append(node); stack.append(node)
        return {"headings": rows, "tree": tree, "unmarked_prose_retained_by_offsets": True}
    if key == "doc_sections":
        text = _str(p, "text"); sections = p.get("sections")
        if sections is None:
            heads = _dispatch("doc_headings", ctx, {"text": text})["headings"]; sections = [{"title": h["title"], "start": h["start"], "end": heads[i + 1]["start"] if i + 1 < len(heads) else len(text)} for i, h in enumerate(heads)]
        valid = sorted((s for s in sections if isinstance(s, dict) and isinstance(s.get("start"), int) and isinstance(s.get("end"), int) and 0 <= s["start"] <= s["end"] <= len(text)), key=lambda s: s["start"])
        return {"segments": [{"title": s.get("title", ""), "start": s["start"], "end": s["end"], "text": text[s["start"] : s["end"]]} for s in valid], "unassigned_characters": max(0, len(text) - sum(s["end"] - s["start"] for s in valid)), "complete_document_understanding": False}
    if key == "doc_hierarchy":
        sections = _arr(p, "sections", 5000); ids = {x.get("id") for x in sections if isinstance(x, dict) and x.get("id")}; orphans = [x.get("id") for x in sections if isinstance(x, dict) and x.get("parent_id") and x["parent_id"] not in ids]
        order = sorted(sections, key=lambda x: (x.get("start", 0), x.get("level", 1)))
        return {"ordered_ids": [x.get("id") for x in order], "orphans": orphans, "parent_cycles": _cycle_nodes({x.get("id"): [x.get("parent_id")] if x.get("parent_id") else [] for x in sections if isinstance(x, dict) and x.get("id")})}
    if key == "doc_crossrefs":
        text = _str(p, "text"); known = set(p.get("known_ids", [])); found = []
        for m in re.finditer(r"(?:§|section|figure|table|equation)\s*([\w.-]+)", text, flags=re.I): found.append({"reference": m.group(1), "start": m.start(), "end": m.end(), "resolved": m.group(1) in known})
        return {"references": found}
    if key == "doc_citations":
        text = _str(p, "text"); patterns = [r"\[[0-9,;\s-]+\]", r"\(([A-Z][A-Za-z-]+(?:\s+et al\.)?,?\s+\d{4}[a-z]?)\)"]; found = []
        for pat in patterns:
            found.extend({"text": m.group(0), "start": m.start(), "end": m.end()} for m in re.finditer(pat, text))
        found.sort(key=lambda x: x["start"])
        return {"citation_candidates": found, "bibliographic_verification": "NOT_PERFORMED"}
    if key == "doc_tables":
        text = _str(p, "text"); out = []
        lines = text.splitlines(); i = 0
        while i + 1 < len(lines):
            if lines[i].strip().startswith("|") and re.match(r"^\s*\|?\s*:?-{3,}", lines[i + 1]):
                headers = [x.strip() for x in lines[i].strip().strip("|").split("|")]; j = i + 2; rows = []
                while j < len(lines) and lines[j].strip().startswith("|"):
                    rows.append([x.strip() for x in lines[j].strip().strip("|").split("|")]); j += 1
                out.append({"headers": headers, "rows": rows, "ragged_rows": [n for n, r in enumerate(rows) if len(r) != len(headers)], "line_range": [i + 1, j]}); i = j
            else: i += 1
        return {"tables": out}
    if key == "doc_equations":
        text = _str(p, "text"); matches = []
        patterns = [(r"\$\$(.+?)\$\$", "display_dollar"), (r"\$(.+?)\$", "inline_dollar"), (r"\\\[(.+?)\\\]", "display_bracket"), (r"\\\((.+?)\\\)", "inline_paren")]
        for pat, typ in patterns:
            matches.extend({"expression": m.group(1), "format": typ, "start": m.start(), "end": m.end()} for m in re.finditer(pat, text, re.S))
        return {"equations": sorted(matches, key=lambda x: x["start"]), "evaluation_performed": False}
    if key == "doc_dependencies":
        text = _str(p, "text"); cmap = _obj(p, "concept_map"); found = []
        for m in re.finditer(r"([^.;\n]{1,120})\s+(?:requires|depends on|prerequisite for)\s+([^.;\n]{1,120})", text, re.I):
            a, b = m.group(1).strip(), m.group(2).strip(); found.append({"source": cmap.get(a), "target": cmap.get(b), "phrases": [a, b], "status": "candidate", "span": [m.start(), m.end()]})
        return {"dependencies": found, "causality_inferred": False}
    if key == "doc_summary":
        segments = _arr(p, "segments", 5000); levels = p.get("levels", ["section", "document"]); out = []
        for level in levels:
            take = segments if level == "section" else segments[:max(1, min(len(segments), 5))]
            snippets = [{"source_id": s.get("source_id"), "section_id": s.get("id"), "text": str(s.get("text", ""))[:int(p.get("max_chars", 500))]} for s in take]
            out.append({"level": level, "extractive_segments": snippets, "synthesis": " ".join(x["text"] for x in snippets)[:int(p.get("max_chars", 1000))], "source_claims_verified": False})
        return {"summaries": out, "coverage_count": len(segments)}
    if key == "doc_scope":
        text = _str(p, "text"); spans = _arr(p, "processed_spans", 10000); valid = sorted([(max(0, int(s[0])), min(len(text), int(s[1]))) for s in spans if isinstance(s, (list, tuple)) and len(s) == 2 and int(s[1]) >= int(s[0])]); merged = []
        for a, b in valid:
            if merged and a <= merged[-1][1]: merged[-1][1] = max(merged[-1][1], b)
            else: merged.append([a, b])
        covered = sum(b-a for a,b in merged)
        return {"source_characters": len(text), "covered_characters": covered, "coverage_ratio": covered / max(1, len(text)), "unprocessed_spans": [[a,b] for a,b in zip([0]+[x[1] for x in merged], [x[0] for x in merged]+[len(text)]) if b>a], "truncated": covered < len(text)}
    if key == "doc_reverse":
        query = _str(p, "query").casefold(); limit = max(1, min(100, int(p.get("limit", 20)))); rows = ctx.store.db.execute("SELECT id,kind,payload FROM nodes WHERE kind IN ('document_segment','knowledge_summary','knowledge') ORDER BY rowid DESC LIMIT 20000").fetchall(); matches = []
        for row in rows:
            item = json.loads(row[2]); source_ids = item.get("source_ids") or item.get("provenance_ids") or ([item["source_id"]] if item.get("source_id") else [])
            if not source_ids: continue
            terms = [query] if query in item else []
            text = " ".join(str(item.get(k, "")) for k in ("text", "content", "summary", "title", "label")); score = text.casefold().count(query)
            if terms or score: matches.append({"id": row[0], "kind": row[1], "score": score, "source_ids": source_ids, "source_locator": item.get("source_locator"), "matched": bool(terms or score)})
        return {"matches": matches[:limit], "ranking_basis": "literal term match over source-linked records", "semantic_search_claimed": False}
    if key in {"doc_comprehend", "doc_sections_comprehend"}:
        sid = _str(p, "source_id"); _, source = _node(ctx, sid)
        policy = (source.get("metadata", {}) or {}).get("source_policy", {})
        if not source.get("allowed") or source.get("status") != "retrieved" or policy.get("internal_reuse_allowed") is False:
            return {"status": "BLOCKED", "reason": "source_not_retrieved_or_internal_reuse_not_allowed", "content_processed": False}
        text = _str(p, "text"); domain = p.get("domain", source.get("domain", "unknown"))
        if key == "doc_comprehend":
            # Invoke the existing canonical processors: segmentation is safe,
            # and comprehension persists source-linked candidates, not truth.
            if registry is None: raise RuntimeError("canonical capability registry is unavailable")
            fragments = registry.invoke("content.segment_mixed", ctx, {"text": text, "source_id": sid})
            result = registry.invoke("content.comprehend", ctx, {"source_id": sid, "text": text, "title": source.get("title", ""), "domain": domain})
            return {"status": result.get("status", "PARTIAL"), "source_id": sid, "fragment_count": len(fragments.get("fragments", [])), "content_coverage": result.get("coverage", {}), "summary_id": result.get("summary_id"), "concept_ids": result.get("concept_ids", []), "method_ids": result.get("method_ids", []), "proposition_ids": result.get("semantic_proposition_ids", []), "limitations": result.get("limitations", [])}
        sectioned = _dispatch("doc_sections", ctx, {"text": text}); rows = sectioned.get("segments", [])[:20]; output = []
        for i, part in enumerate(rows):
            section_text = part["text"]
            if not section_text.strip(): continue
            if registry is None: raise RuntimeError("canonical capability registry is unavailable")
            result = registry.invoke("content.comprehend", ctx, {"source_id": sid, "text": section_text, "title": f"{source.get('title','')} / {part.get('title','section '+str(i+1))}", "domain": domain, "max_characters": min(12000, len(section_text))})
            output.append({"section_index": i, "title": part.get("title"), "start": part["start"], "end": part["end"], "status": result.get("status"), "summary_id": result.get("summary_id"), "concept_ids": result.get("concept_ids", []), "proposition_ids": result.get("semantic_proposition_ids", []), "coverage": result.get("coverage", {})})
        return {"status": "PARTIAL" if sectioned.get("unassigned_characters") else "COMPLETED", "source_id": sid, "sections_processed": len(output), "sections": output, "unassigned_characters": sectioned.get("unassigned_characters"), "sections_not_processed": max(0, len(rows)-len(output)), "source_text_retained": False}
    if key == "doc_citation_resolve":
        extracted = _dispatch("doc_citations", ctx, {"text": _str(p, "text")}); limit = max(1, min(500, int(p.get("limit", 100))))
        rows = ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='source' ORDER BY updated_at DESC LIMIT 10000").fetchall(); sources = [json.loads(r[0]) for r in rows]; resolved, unresolved = [], []
        for cit in extracted["citation_candidates"]:
            tokens = set(_tokens(cit["text"])); matches = []
            for source in sources:
                candidate = " ".join(str(source.get(k, "")) for k in ("title", "author", "published_at", "uri")); overlap = len(tokens & set(_tokens(candidate))) / max(1, len(tokens))
                if overlap >= 0.6: matches.append({"source_id": source.get("id"), "token_overlap": overlap, "title": source.get("title")})
            row = {**cit, "matches": sorted(matches, key=lambda x:x["token_overlap"], reverse=True)[:3]}
            (resolved if row["matches"] else unresolved).append(row)
        return {"resolved_candidates": resolved[:limit], "unresolved": unresolved[:limit], "bibliographic_identity_verified": False}

    # F05 concept operators.
    if key == "concept_validate":
        d = _obj(p, "definition"); fields = ("label", "definition", "domain", "properties", "conditions", "exceptions", "limitations", "provenance_ids"); present = [k for k in fields if d.get(k)]; missing = [k for k in fields if k not in present]
        return {"present": present, "missing": missing, "substantive_definition_ready": all(d.get(k) for k in ("label", "definition", "domain")), "scientific_validation": False}
    if key == "concept_property_roles":
        props = _arr(p, "properties", 2000); groups = defaultdict(list); known = {"necessary", "characteristic", "functional", "constitutive", "contextual", "quantitative", "qualitative", "exception"}
        for x in props:
            role = x.get("role") if isinstance(x, dict) else None; groups[role if role in known else "unclassified"].append(x)
        return {"properties_by_declared_role": dict(groups), "roles_inferred": False}
    if key == "concept_requirements":
        concept, inst = _obj(p, "concept"), _obj(p, "instance"); needed = concept.get("necessary_properties", []); outcomes = []
        for x in needed:
            path = x.get("path") if isinstance(x, dict) else str(x); expected = x.get("value") if isinstance(x, dict) else None; actual = _field(inst, path)
            outcomes.append({"path": path, "present": actual is not None, "matches_declared_value": actual == expected if expected is not None else None})
        return {"outcomes": outcomes, "satisfied": all(x["present"] and x["matches_declared_value"] is not False for x in outcomes), "definition_completeness": "UNKNOWN"}
    if key == "concept_constituents":
        a, b = _arr(p, "left", 2000), _arr(p, "right", 2000); norm = lambda x: _json(x)
        aa, bb = {norm(x) for x in a}, {norm(x) for x in b}
        return {"left_only": sorted(aa-bb), "right_only": sorted(bb-aa), "shared": sorted(aa&bb), "order_sensitive": False, "identity_established": False}
    if key == "concept_context":
        defs = _arr(p, "definitions", 5000); groups = defaultdict(list)
        for d in defs:
            if not isinstance(d, dict): continue
            context = tuple((k, _json(d.get(k, "unknown"))) for k in ("domain", "valid_time", "language", "reference_frame")); groups[context].append(d)
        return {"context_groups": [{"context": dict(k), "definition_ids": [x.get("id") for x in v], "definitions": v} for k,v in groups.items()], "cross_context_identity_inferred": False}
    if key in {"concept_homonyms", "concept_senses"}:
        ids = _arr(p, "concept_ids", 1000); rows = _records(ctx, ids); groups = defaultdict(list)
        for x in rows: groups[str(x["record"].get("label", "")).casefold()].append(x["record"])
        if key == "concept_homonyms":
            return {"label_groups": [{"label": k, "ids": [x["id"] for x in v], "distinct_definition_hashes": len({_sha(x.get("definition")) for x in v}), "merge_recommended": False} for k,v in groups.items() if len(v)>1]}
        return {"senses": [{"label": k, "records": [{"id": x["id"], "domain": x.get("domain"), "definition": x.get("definition"), "provenance_ids": x.get("provenance_ids", [])} for x in v]} for k,v in groups.items()]}
    if key in {"concept_generalize", "concept_diff"}:
        a, b = _obj(p, "specific" if key == "concept_generalize" else "left"), _obj(p, "general" if key == "concept_generalize" else "right")
        if key == "concept_generalize":
            ap, bp = set(a.get("properties", [])), set(b.get("properties", [])); return {"direction": "specific_to_general_candidate", "shared_required_properties": sorted(ap & bp), "specific_only": sorted(ap-bp), "general_only": sorted(bp-ap), "candidate": bp <= ap, "conditions": ["Property inclusion is structural evidence only; domain meanings and exceptions require validation."]}
        paths = sorted(a.keys() | b.keys()); return {"added": {k:b[k] for k in paths if k not in a}, "removed": {k:a[k] for k in paths if k not in b}, "changed": {k:{"left":a[k],"right":b[k]} for k in paths if k in a and k in b and a[k] != b[k]}}
    if key == "concept_specialize":
        concept = _obj(p, "concept"); cond = _arr(p, "conditions", 1000); result = {"base_concept_id": concept.get("id"), "base_definition": concept, "added_conditions": cond, "epistemic_status": "candidate_specialization", "not_equivalent_to_base": bool(cond)}
        return _persist(ctx, "concept_specialization_candidate_v033", result, "uwg.v033.concept-specialization")
    if key == "concept_dependencies":
        start = _str(p, "concept_id"); depth = max(1, min(10, int(p.get("depth", 4)))); seen, queue, edges, graph = {start}, deque([(start,0)]), [], defaultdict(list)
        while queue:
            current, d = queue.popleft()
            if d >= depth: continue
            for e in _edges(ctx, current, 200):
                if e.get("predicate") not in {"DEPENDS_ON", "PREREQUISITE_FOR", "REQUIRES"} or e.get("subject_id") != current: continue
                a, b = e.get("subject_id"), e.get("object_id"); nxt = b
                edges.append({"edge_id":e.get("id"),"from":current,"to":nxt,"predicate":e.get("predicate")}); graph[current].append(nxt)
                if nxt and nxt not in seen: seen.add(nxt); queue.append((nxt,d+1))
        return {"start": start, "record_ids": sorted(seen), "edges": edges, "cycles": _cycle_nodes(graph), "depth_limit": depth}
    if key == "concept_examples":
        concept, examples = _obj(p,"concept"), _arr(p,"examples",1000); req = [x.get("path") if isinstance(x,dict) else str(x) for x in concept.get("necessary_properties",[])]; out=[]
        for i,ex in enumerate(examples):
            props = ex.get("properties", ex) if isinstance(ex,dict) else {}; out.append({"index":i,"present_properties":[x for x in req if _field(props,x) is not None],"missing_properties":[x for x in req if _field(props,x) is None],"classification":"unassessed"})
        return {"examples":out,"coverage_by_required_property":{x:sum(x not in y["missing_properties"] for y in out) for x in req}}
    if key == "concept_counterexample":
        concept, case = _obj(p,"concept"), _obj(p,"case"); conflicts=[]
        for item in concept.get("necessary_properties",[]):
            path=item.get("path") if isinstance(item,dict) else str(item); expected=item.get("value") if isinstance(item,dict) else None; actual=_field(case,path)
            if actual is not None and expected is not None and actual != expected: conflicts.append({"path":path,"expected":expected,"actual":actual})
        return {"conflicting_declared_conditions":conflicts,"counterexample_status":"candidate" if conflicts else "not_established","concept_refutation_inferred":False}
    if key == "concept_revise":
        cid=_str(p,"concept_id"); _,old=_node(ctx,cid); changes=_obj(p,"changes"); rev={"record_type":"concept_definition_revision_v033","concept_id":cid,"previous_hash":_sha(old),"changes":changes,"evidence_ids":_arr(p,"evidence_ids",500,False),"epistemic_status":"revision_candidate","automatic_replacement":False}
        return _persist(ctx,"concept_definition_revision_v033",rev,"uwg.v033.concept-revision")
    if key == "concept_characterize":
        if registry is None: raise RuntimeError("canonical capability registry is unavailable")
        return registry.invoke("concept.characterize_from_evidence", ctx, {"concept_id": _str(p,"concept_id")})
    if key == "concept_extract":
        sid = _str(p,"source_id"); _,source=_node(ctx,sid); text=_str(p,"text"); policy=(source.get("metadata",{}) or {}).get("source_policy",{})
        if not source.get("allowed") or source.get("status")!="retrieved" or policy.get("internal_reuse_allowed") is False:
            return {"status":"BLOCKED","reason":"source_not_retrieved_or_internal_reuse_not_allowed"}
        if registry is None: raise RuntimeError("canonical capability registry is unavailable")
        result=registry.invoke("content.comprehend",ctx,{"source_id":sid,"text":text,"title":source.get("title",""),"domain":p.get("domain",source.get("domain","unknown"))})
        return {"status":result.get("status"),"source_id":sid,"concept_ids":result.get("concept_ids",[]),"method_ids":result.get("method_ids",[]),"proposition_ids":result.get("semantic_proposition_ids",[]),"summary_id":result.get("summary_id"),"coverage":result.get("coverage",{}),"limitations":result.get("limitations",[])}

    # F06 graph/relation operators.
    if key == "rel_validate":
        r=_obj(p,"relation"); issues=[]
        for field in ("subject_id","object_id","predicate"):
            if not r.get(field): issues.append(f"missing:{field}")
        if r.get("subject_id") == r.get("object_id") and not r.get("self_relation_allowed"): issues.append("self_loop_requires_explicit_allowance")
        return {"valid":not issues,"issues":issues,"epistemic_status":r.get("epistemic_status","unknown"),"provenance_present":bool(r.get("provenance_ids") or r.get("evidence_ids"))}
    if key in {"rel_inverse","rel_reciprocity"}:
        rid=_str(p,"relation_id"); edge=_edge(ctx,rid)
        if not edge: return {"status":"NOT_FOUND","relation_id":rid}
        if key=="rel_inverse": return {"edge_id":rid,"from":edge.get("object_id"),"to":edge.get("subject_id"),"predicate":edge.get("predicate"),"view_only":True,"reverse_relation_asserted":False}
        found=[]
        for e in _edges(ctx,edge.get("object_id","")):
            if e.get("subject_id")==edge.get("object_id") and e.get("object_id")==edge.get("subject_id") and e.get("predicate")==edge.get("predicate"): found.append(e.get("id"))
        return {"edge_id":rid,"explicit_reverse_edge_ids":found,"reverse_edge_exists":bool(found),"reciprocity_status":"UNKNOWN_WITHOUT_PREDICATE_SEMANTICS","symmetry_inferred":False}
    if key == "rel_adjacency":
        ids=_arr(p,"record_ids",1000); allow=set(ids); index={x:[] for x in ids}
        for rid in ids:
            for e in _edges(ctx,rid,500):
                a,b=e.get("subject_id"),e.get("object_id")
                if a in allow and b in allow: index[a].append({"to":b,"edge_id":e.get("id"),"predicate":e.get("predicate"),"epistemic_status":e.get("epistemic_status")})
        return {"adjacency":index,"directed":True,"edge_count":sum(map(len,index.values()))}
    if key in {"rel_path","rel_reverse_path"}:
        reverse=key=="rel_reverse_path"; target=_str(p,"target_id"); source=_str(p,"source_id") if not reverse else None
        depth=max(1,min(12,int(p.get("depth",5)))); allow=set(p.get("predicates",[])); start=target if reverse else source
        queue=deque([(start,[start],[])]); seen={start:0}; results=[]
        while queue and len(results)<100:
            here,nodes,path_edges=queue.popleft()
            if len(path_edges)>=depth: continue
            for e in _edges(ctx,here,500):
                if allow and e.get("predicate") not in allow: continue
                a,b=e.get("subject_id"),e.get("object_id")
                if reverse:
                    if b!=here: continue
                    nxt=a
                else:
                    if a!=here: continue
                    nxt=b
                if not nxt or nxt in nodes: continue
                new_nodes=nodes+[nxt]; new_edges=path_edges+[e.get("id")]
                if reverse or nxt==target:
                    results.append({"record_ids":list(reversed(new_nodes)) if reverse else new_nodes,"edge_ids":list(reversed(new_edges)) if reverse else new_edges})
                    if not reverse: continue
                if not reverse and nxt==target: continue
                if seen.get(nxt,99)>=len(new_edges): seen[nxt]=len(new_edges); queue.append((nxt,new_nodes,new_edges))
        return {"paths":results,"search_direction":"incoming" if reverse else "outgoing","max_depth":depth}
    if key == "rel_compat":
        rows=_arr(p,"relations",1000); out=[]
        for i,a in enumerate(rows):
            for b in rows[i+1:]:
                cond_a=set(map(_json,a.get("conditions",[]))); cond_b=set(map(_json,b.get("conditions",[])))
                left_type,right_type=a.get("object_type"),b.get("subject_type")
                endpoint="UNKNOWN" if left_type is None or right_type is None else left_type==right_type
                out.append({"left":a.get("id"),"right":b.get("id"),"same_predicate":a.get("predicate")==b.get("predicate"),"endpoint_types_compatible":endpoint,"shared_conditions":len(cond_a&cond_b),"conditions_conflict":bool(cond_a and cond_b and not cond_a&cond_b)})
        return {"comparisons":out}
    if key == "rel_compose":
        ids=_arr(p,"edge_ids",2)
        if len(ids)!=2: raise ValueError("exactly two edge IDs are required")
        first=_edge(ctx,ids[0]); second=_edge(ctx,ids[1]); rule=_obj(p,"rule")
        if first is None or second is None: return {"status":"NOT_FOUND","missing_edge_ids":[x for x,y in zip(ids,(first,second)) if y is None]}
        if first.get("object_id")!=second.get("subject_id"): return {"status":"INCOMPATIBLE","reason":"edges_are_not_connected"}
        if not rule.get("output_predicate") or not rule.get("allowed_input_predicates")==[first.get("predicate"),second.get("predicate")]: return {"status":"BLOCKED","reason":"explicit_ordered_rule_required"}
        conditions=_arr(p,"conditions",100)
        result={"subject_id":first["subject_id"],"object_id":second["object_id"],"predicate":rule["output_predicate"],"record_type":"relation_composition_candidate_v033","input_edge_ids":ids,"composition_rule":rule,"conditions":conditions,"epistemic_status":"candidate","causality_inferred":False}
        result=_persist(ctx,"relation_composition_candidate_v033",result,"uwg.v033.relation-compose")
        return {"status":"CANDIDATE_COMPOSED","relation":result}
    if key == "rel_conditions":
        relation, context=_obj(p,"relation"),_obj(p,"context"); outcomes=[]
        for c in relation.get("conditions",[]):
            if isinstance(c,dict):
                path=c.get("path",""); actual=_field(context,path); expected=c.get("value"); outcomes.append({"condition":c,"status":"UNKNOWN" if actual is None else "SATISFIED" if actual==expected else "CONFLICT","actual":actual})
            else: outcomes.append({"condition":c,"status":"UNKNOWN"})
        return {"outcomes":outcomes,"all_satisfied":bool(outcomes) and all(x["status"]=="SATISFIED" for x in outcomes)}
    if key == "rel_temporal":
        a,b=_obj(p,"left"),_obj(p,"right"); fa,fb=a.get("temporal",{}),b.get("temporal",{}); sa,ea=fa.get("start",a.get("start")),fa.get("end",a.get("end",fa.get("start",a.get("start")))); sb,eb=fb.get("start",b.get("start")),fb.get("end",b.get("end",fb.get("start",b.get("start"))))
        if any(x is None for x in (sa,ea,sb,eb)) or not a.get("frame_id") or a.get("frame_id")!=b.get("frame_id"): return {"relation":"UNKNOWN","reason":"missing_or_incompatible_temporal_frame"}
        try: rel="before" if ea<sb else "after" if eb<sa else "overlaps"
        except TypeError: return {"relation":"UNKNOWN","reason":"interval_endpoints_are_not_comparable"}
        return {"relation":rel,"frame_id":a.get("frame_id"),"time_roles_preserved":True}
    if key == "rel_partwhole":
        edges=_arr(p,"edges",5000); issues=[]
        for e in edges:
            if e.get("subject_id")==e.get("object_id"): issues.append({"edge_id":e.get("id"),"issue":"self_containment"})
        pairs={(e.get("subject_id"),e.get("object_id")) for e in edges if e.get("predicate") in {"PART_OF","CONTAINS"}}
        for a,b in pairs:
            if (b,a) in pairs: issues.append({"pair":[a,b],"issue":"mutual_containment_candidate"})
        return {"findings":issues,"edges_deleted":False,"cycles_are_world_error":False}
    if key == "rel_cycles":
        ids=_arr(p,"record_ids",1000); allowed=set(ids); graph={x:[] for x in ids}
        for rid in ids:
            for e in _edges(ctx,rid,500):
                if e.get("subject_id") in allowed and e.get("object_id") in allowed: graph[e["subject_id"]].append((e["object_id"],e.get("predicate"),e.get("id")))
        cycles=[]; budget=[0]; truncated=False
        def dfs(start,node,path,edgepath,depth):
            nonlocal truncated
            if budget[0] >= 50000 or len(cycles) >= 500:
                truncated=True; return
            budget[0] += 1
            if depth>min(10,int(p.get("depth",5))): return
            for nxt,pred,eid in graph.get(node,[]):
                if nxt==start and len(path)>1: cycles.append({"record_ids":path+[start],"edge_ids":edgepath+[eid]})
                elif nxt not in path: dfs(start,nxt,path+[nxt],edgepath+[eid],depth+1)
                if truncated: return
        for start in ids[:100]:
            dfs(start,start,[start],[],0)
            if truncated: break
        unique={_json(x["edge_ids"]):x for x in cycles}
        return {"cycles":list(unique.values())[:200],"classification":"topological_cycles_preserved","cycle_means_error":False,"search_steps":budget[0],"search_truncated":truncated}
    if key == "rel_invariants":
        sides=[]
        for label in ("left_ids","right_ids"):
            ids=_arr(p,label,1000); edges=[]
            for rid in ids: edges.extend(e for e in _edges(ctx,rid,500) if e.get("subject_id") in ids and e.get("object_id") in ids)
            sides.append({"node_count":len(ids),"edge_count":len({e.get("id") for e in edges}),"predicate_counts":dict((x,len([e for e in edges if e.get("predicate")==x])) for x in sorted({e.get("predicate") for e in edges}))})
        return {"left":sides[0],"right":sides[1],"structural_invariants_equal":sides[0]==sides[1],"semantic_equivalence":"UNKNOWN"}
    if key == "rel_evidence":
        r=_obj(p,"relation"); ids=set(r.get("provenance_ids",[])+r.get("evidence_ids",[])); found=[]; missing=[]
        for rid in ids:
            try: kind,rec=_node(ctx,rid); found.append({"id":rid,"kind":kind})
            except ValueError: missing.append(rid)
        return {"relation_id":r.get("id"),"evidence_records":found,"missing_evidence_ids":sorted(missing),"support_strength_inferred":False}
    if key == "rel_extract_source":
        sid=_str(p,"source_id"); _,source=_node(ctx,sid); text=_str(p,"text"); policy=(source.get("metadata",{}) or {}).get("source_policy",{})
        if not source.get("allowed") or source.get("status")!="retrieved" or policy.get("internal_reuse_allowed") is False: return {"status":"BLOCKED","reason":"source_not_retrieved_or_internal_reuse_not_allowed"}
        if registry is None: raise RuntimeError("canonical capability registry is unavailable")
        result=registry.invoke("content.comprehend",ctx,{"source_id":sid,"text":text,"title":source.get("title",""),"domain":p.get("domain",source.get("domain","unknown"))})
        prop_ids=result.get("semantic_proposition_ids",[]); assertions=result.get("semantic_assertion_ids",[])
        return {"status":result.get("status"),"source_id":sid,"proposition_ids":prop_ids,"assertion_ids":assertions,"relations": [e for rid in prop_ids+assertions for e in _edges(ctx,rid,30)],"coverage":result.get("coverage",{}),"causality_inferred":False}

    # F07 world operators.
    if key == "state_validate":
        s=_obj(p,"state"); vars_=s.get("variables",{}); issues=[]
        if not isinstance(vars_,dict): issues.append("variables_not_object")
        else:
            for name,val in vars_.items():
                if not isinstance(val,dict) or "value" not in val: issues.append(f"untyped_variable:{name}")
        if not s.get("context"): issues.append("context_missing")
        return {"valid":not issues,"issues":issues,"temporal_role":s.get("time_role","unknown"),"model_executable":False}
    if key in {"state_compare","state_delta"}:
        a,b=_obj(p,"left"),_obj(p,"right"); av,bv=a.get("variables",{}),b.get("variables",{}); results=[]
        same_context=a.get("context")==b.get("context") and bool(a.get("context")); same_frame=bool(a.get("frame_id")) and a.get("frame_id")==b.get("frame_id")
        for name in sorted(av.keys() | bv.keys()):
            if name not in av or name not in bv: results.append({"variable":name,"status":"MISSING_ON_ONE_SIDE"}); continue
            x,y=av[name],bv[name]; xu=x.get("unit") if isinstance(x,dict) else None; yu=y.get("unit") if isinstance(y,dict) else None
            if xu!=yu: results.append({"variable":name,"status":"INCOMPATIBLE_UNITS","left_unit":xu,"right_unit":yu}); continue
            xv=x.get("value") if isinstance(x,dict) else x; yv=y.get("value") if isinstance(y,dict) else y
            if isinstance(xv,(int,float)) and isinstance(yv,(int,float)) and xu is None: results.append({"variable":name,"status":"UNKNOWN_UNIT","left":xv,"right":yv,"delta_computed":False})
            elif isinstance(xv,(int,float)) and isinstance(yv,(int,float)) and (not same_context or not same_frame): results.append({"variable":name,"status":"CONTEXT_MISMATCH","left":xv,"right":yv,"delta_computed":False,"unit":xu})
            elif isinstance(xv,(int,float)) and isinstance(yv,(int,float)): results.append({"variable":name,"status":"COMPARABLE","left":xv,"right":yv,"delta":yv-xv,"unit":xu})
            else: results.append({"variable":name,"status":"COMPARED_EXACTLY","left":xv,"right":yv,"changed":xv!=yv})
        return {"comparison":results,"same_context":same_context,"same_time_frame":same_frame,"causality_inferred":False,"operation":"delta" if key=="state_delta" else "comparison"}
    if key == "transition_validate":
        t=_obj(p,"transition"); issues=[]
        for f in ("source_state_id","target_state_id","transformation"): 
            if not t.get(f): issues.append(f"missing:{f}")
        if t.get("source_state_id")==t.get("target_state_id") and not t.get("cycle_allowed"): issues.append("cycle_condition_unspecified")
        return {"valid":not issues,"issues":issues,"observation_claimed":False}
    if key == "transition_project":
        state=_obj(p,"state"); assignments=_obj(p,"assignments"); conditions=_arr(p,"conditions",200); out=json.loads(_json(state)); vars_=out.setdefault("variables",{}); before=set(vars_)
        for k,v in assignments.items(): vars_[k]=v
        missing=[x for x in conditions if not isinstance(x,dict) or _field(out,x.get("path",""))!=x.get("value")]
        return {"projected_state":out,"changed_variables":sorted(assignments),"untouched_variables":sorted(before-set(assignments)),"unsatisfied_conditions":missing,"status":"PROJECTED" if not missing else "CONDITIONS_UNMET","observation_or_simulation":False}
    if key == "phenomenon_decompose":
        pid=_str(p,"phenomenon_id"); phenomenon=_node(ctx,pid)[1]; components=_arr(p,"components",1000); known=set()
        for c in components:
            if isinstance(c,dict) and c.get("id"): known.add(c["id"])
        unresolved=[]
        for c in components:
            if isinstance(c,dict) and c.get("record_id"):
                try: _node(ctx,c["record_id"])
                except ValueError: unresolved.append(c["record_id"])
        result={"phenomenon_id":pid,"phenomenon":phenomenon,"components":components,"interactions":p.get("interactions",[]),"unresolved_record_ids":unresolved,"epistemic_status":"decomposition_candidate","causal_mechanism_established":False}
        return _persist(ctx,"phenomenon_decomposition_v033",result,"uwg.v033.phenomenon-decomposition")
    if key == "system_compose":
        ids=_arr(p,"subsystem_ids",500); subs=[_node(ctx,x)[1] for x in ids]; ports=[]
        for sid,s in zip(ids,subs):
            for port in s.get("interfaces",[]): ports.append({"subsystem_id":sid,**port})
        groups=defaultdict(list)
        for port in ports: groups[(port.get("name"),port.get("direction"))].append(port)
        return _persist(ctx,"system_composition_projection_v033",{"subsystem_ids":ids,"subsystems":subs,"interfaces":ports,"ambiguous_ports":[list(k) for k,v in groups.items() if len(v)>1],"physical_system_validated":False},"uwg.v033.system-compose")
    if key == "system_interfaces":
        a,b=_obj(p,"left"),_obj(p,"right"); pa=a.get("interfaces",[]); pb=b.get("interfaces",[]); match=[]; conflict=[]
        for x in pa:
            for y in pb:
                if x.get("name")==y.get("name"):
                    row={"name":x.get("name"),"left_direction":x.get("direction"),"right_direction":y.get("direction"),"left_type":x.get("type"),"right_type":y.get("type")}; (match if x.get("type")==y.get("type") and x.get("direction")!=y.get("direction") else conflict).append(row)
        return {"matching_ports":match,"incompatible_or_unpaired_ports":conflict,"physical_compatibility":"NOT_ESTABLISHED"}
    if key == "interaction_record":
        parts=_arr(p,"participants",100); interaction=_obj(p,"interaction"); result={"record_type":"world_interaction_v033","participants":parts,"interaction":interaction,"evidence_ids":_arr(p,"evidence",500,False),"epistemic_status":p.get("epistemic_status","candidate"),"conditions":_arr(p,"conditions",200,False)}
        return _persist(ctx,"world_interaction_v033",result,"uwg.v033.interaction")
    if key == "feedback_classify":
        ids=_arr(p,"edge_ids",1000); edges=[_edge(ctx,x) for x in ids]; edges=[e for e in edges if e is not None]; graph=defaultdict(list)
        for e in edges: graph[e.get("subject_id")].append(e.get("object_id"))
        cycles=_cycle_nodes(graph); return {"edge_ids":ids,"cycle_nodes":cycles,"topology":"closed_loop_candidate" if cycles else "no_cycle_found_in_supplied_edges","feedback_sign":"UNKNOWN","dynamics_simulated":False}
    if key == "observation_attach":
        oid,sid=_str(p,"observation_id"),_str(p,"state_id"); okind,obs=_node(ctx,oid); skind,state=_node(ctx,sid)
        if okind!="observation" or skind not in {"world_state","world_state_v033"}: return {"status":"BLOCKED","reason":"record_kinds_not_observation_and_state"}
        from .contracts import RelationRecord
        edge=RelationRecord(subject_id=oid,object_id=sid,participants=[oid,sid],participant_roles={oid:"observation",sid:"represented_state"},predicate="OBSERVATION_REPRESENTS_STATE",epistemic_status="observed",provenance_ids=list(dict.fromkeys(obs.get("provenance_ids",[])+state.get("provenance_ids",[]))),context={"measurement_context_retained":True})
        ctx.store.put_edge(edge); return {"relation_id":edge.id,"status":"LINKED","causal_claim":False}
    if key == "world_describe":
        rid=_str(p,"record_id"); kind,rec=_node(ctx,rid); edges=_edges(ctx,rid,300)
        return {"id":rid,"kind":kind,"record":rec,"direct_relations":edges,"unknown_fields_retained":True}
    if key == "property_compare":
        a,b=_obj(p,"left"),_obj(p,"right"); paths=_arr(p,"property_paths",500); results=[]
        for path in paths:
            x,y=_field(a,path),_field(b,path); ux=x.get("unit") if isinstance(x,dict) else None; uy=y.get("unit") if isinstance(y,dict) else None
            if x is None or y is None: results.append({"path":path,"status":"MISSING"})
            elif ux!=uy: results.append({"path":path,"status":"UNIT_MISMATCH","left_unit":ux,"right_unit":uy})
            elif isinstance(x,dict) and isinstance(x.get("value"),(int,float)) and not isinstance(x.get("value"),bool) and ux is None: results.append({"path":path,"status":"UNKNOWN_UNIT","equal":x==y})
            elif isinstance(x,(int,float)) and not isinstance(x,bool) and ux is None: results.append({"path":path,"status":"UNKNOWN_UNIT","equal":x==y})
            else: results.append({"path":path,"status":"COMPARABLE" if type(x)==type(y) else "TYPE_MISMATCH","equal":x==y})
        return {"results":results,"unit_conversion_performed":False}
    if key == "state_from_observation":
        oid=_str(p,"observation_id"); kind,obs=_node(ctx,oid)
        if kind!="observation": return {"status":"BLOCKED","reason":"record_is_not_observation"}
        vars_={}
        for name in ("value","values","measurements","variables"):
            value=obs.get(name)
            if name=="value" and value is not None: vars_[obs.get("quantity","value")]={"value":value,"unit":obs.get("unit"),"uncertainty":obs.get("uncertainty")}
            elif name in {"values","measurements","variables"} and isinstance(value,dict): vars_.update(value)
        state={"record_type":"world_state_v033","label":f"Measured state from {oid}","variables":vars_,"context":obs.get("conditions",obs.get("context",{})),"frame_id":p.get("frame_id",obs.get("frame_id")),"time_role":obs.get("time_role","observation_time"),"provenance_ids":list(dict.fromkeys(obs.get("provenance_ids",[]))),"source_observation_ids":[oid],"epistemic_status":"observation_projection","unobserved_variables_inferred":False}
        state=_persist(ctx,"world_state_v033",state,"uwg.v033.observation-state")
        return {"status":"PERSISTED","state":state,"measured_variable_count":len(vars_),"observation_id":oid}
    if key == "transition_from_states":
        a_id,b_id=_str(p,"source_state_id"),_str(p,"target_state_id"); _,a=_node(ctx,a_id); _,b=_node(ctx,b_id)
        delta=_dispatch("state_delta",ctx,{"left":a,"right":b}); transition={"record_type":"world_transition_v033","source_state_id":a_id,"target_state_id":b_id,"delta":delta["comparison"],"conditions":p.get("conditions",[]),"epistemic_status":"descriptive_transition_candidate","causal_mechanism_established":False,"simulation_performed":False}
        return {"status":"PERSISTED_CANDIDATE","transition":_persist(ctx,"world_transition_v033",transition,"uwg.v033.state-transition")}

    # F08 representations and transformation operators.
    if key == "field_project":
        rec=_obj(p,"record"); paths=_arr(p,"field_paths",1000); result={}; missing=[]
        for path in paths:
            value=_field(rec,str(path))
            if value is None: missing.append(path)
            else: result[path]=value
        all_paths=list(rec.keys()); return {"projection":result,"requested_missing_paths":missing,"omitted_top_level_fields":sorted(set(all_paths)-{str(x).split(".")[0] for x in paths}),"transformation_executed":True}
    if key == "edges_reify":
        edges=_arr(p,"edges",5000); rows=[]
        for e in edges:
            if not isinstance(e,dict) or not e.get("subject_id") or not e.get("object_id"): continue
            row={"record_type":"reified_relation_v033","source_edge_id":e.get("id"),"subject_id":e["subject_id"],"object_id":e["object_id"],"predicate":e.get("predicate"),"participant_roles":e.get("participant_roles",{}),"epistemic_status":e.get("epistemic_status","unknown"),"provenance_ids":e.get("provenance_ids",[])}
            rows.append(_persist(ctx,"reified_relation_v033",row,"uwg.v033.reified-edge"))
        return {"relations":rows,"count":len(rows),"edge_semantics_preserved":True}
    if key == "loss_assess":
        a,b=_obj(p,"source"),_obj(p,"transformed"); flatten=lambda x,prefix="": {((prefix+"."+k) if prefix else k):v for k,val in x.items() for v in ([val] if not isinstance(val,dict) else [None])} | {path:sub for k,val in x.items() if isinstance(val,dict) for path,sub in flatten(val,(prefix+"."+k) if prefix else k).items()}
        aa,bb=flatten(a),flatten(b); return {"retained_paths":sorted(aa.keys()&bb.keys()),"lost_paths":sorted(aa.keys()-bb.keys()),"added_paths":sorted(bb.keys()-aa.keys()),"changed_paths":sorted(k for k in aa.keys()&bb.keys() if aa[k]!=bb[k]),"exact_reconstruction":aa==bb}
    if key == "transform_compose":
        rec=_obj(p,"record"); steps=_arr(p,"transformations",100); out=json.loads(_json(rec)); conflicts=[]; applied=[]
        for i,step in enumerate(steps):
            if not isinstance(step,dict) or step.get("type") not in {"rename", "select", "set_literal", "drop"}: conflicts.append({"step":i,"status":"UNSUPPORTED"}); continue
            typ=step["type"]
            if typ=="rename":
                src,dst=step.get("from"),step.get("to")
                if src not in out or dst in out: conflicts.append({"step":i,"status":"CONFLICT"}); continue
                out[dst]=out.pop(src)
            elif typ=="select": out={k:out[k] for k in step.get("fields",[]) if k in out}
            elif typ=="set_literal": out[step.get("field")]=step.get("value")
            elif typ=="drop": out.pop(step.get("field"),None)
            applied.append(i)
        return {"transformed":out,"applied_steps":applied,"conflicts":conflicts,"reversibility":"not_established"}
    if key == "transform_compare":
        a,b=_obj(p,"left"),_obj(p,"right"); keys=("input_type","output_type","field_mapping","invariants","conditions"); diffs={k:{"left":a.get(k),"right":b.get(k)} for k in keys if a.get(k)!=b.get(k)}
        return {"compatible_structure":not diffs,"differences":diffs,"same_transformation_proven":False}
    if key == "representation_expand":
        root=_obj(p,"record"); paths=_arr(p,"reference_paths",100); depth=max(0,min(5,int(p.get("depth",1)))); budget=max(1,min(500,int(p.get("record_budget",100)))); seen={}; unresolved=[]
        def expand(obj,d):
            if d>=depth or len(seen)>=budget: return obj
            for path in paths:
                rid=_field(obj,path)
                if not isinstance(rid,str): continue
                if rid in seen: continue
                try: kind,node=_node(ctx,rid); seen[rid]={"id":rid,"kind":kind,"record":node}; expand(node,d+1)
                except ValueError: unresolved.append(rid)
            return obj
        expand(root,0); return {"root":root,"expanded_records":list(seen.values()),"unresolved_references":sorted(set(unresolved)),"budget_exhausted":len(seen)>=budget}
    if key == "representation_filter":
        rows=_arr(p,"records",10000); predicates=_arr(p,"predicates",1000); included=[]; outcomes=[]
        for i,row in enumerate(rows):
            checks=[]
            for pred in predicates:
                actual=_field(row,str(pred.get("path",""))); op=pred.get("op"); expected=pred.get("value")
                try: val={"eq":actual==expected,"ne":actual!=expected,"exists":actual is not None,"in":actual in expected,"contains":expected in actual}[op]
                except Exception: val=False
                checks.append(bool(val))
            yes=all(checks) if predicates else True
            (included if yes else outcomes).append(i if not yes else row)
        return {"included":included,"excluded_indexes":outcomes,"predicate_logic":"AND","predicate_outcomes_detailed":False}
    if key == "representation_jsonld":
        rows=_arr(p,"records",5000); context=_obj(p,"context"); graph=[]; unmapped=[]
        for row in rows:
            if not isinstance(row,dict): continue
            node={"@id":row.get("id",stable_identifier("uwg.v033.jsonld-row",_sha(row)))}
            for k,v in row.items():
                if k=="id": continue
                term=context.get(k)
                if term: node[term]=v
                else: node[k]=v; unmapped.append(k)
            graph.append(node)
        return {"@context":context,"@graph":graph,"unmapped_fields":sorted(set(unmapped)),"semantic_completeness":"UNKNOWN"}

    # F14/F17 graph/path/patrimony consumers.
    if key == "path_reuse":
        q=_str(p,"query"); target=str(p.get("target_id","")); rows=ctx.store.db.execute("SELECT id,kind,payload FROM nodes WHERE kind IN ('path','exploration_path','dynamic_path_candidate') ORDER BY updated_at DESC LIMIT 10000").fetchall(); found=[]
        for row in rows:
            rec=json.loads(row[2]); text=_json(rec); score=sum(1 for t in set(_tokens(q)) if t in text.casefold()); linked=target and target in text
            if score or linked: found.append({"id":row[0],"kind":row[1],"score":score,"target_linked":bool(linked),"record":rec})
        found.sort(key=lambda x:(x["target_linked"],x["score"]),reverse=True); return {"paths":found[:50],"paths_executed":False,"ranking_semantic":False}
    if key == "path_coverage":
        pid=_str(p,"path_id"); _,r=_node(ctx,pid); keys={"sources":r.get("source_ids") or r.get("sources"),"steps":r.get("steps") or r.get("operations"),"outcome":r.get("outcome") or r.get("result"),"verification":r.get("verification")}; return {"path_id":pid,"coverage":{k:bool(v) for k,v in keys.items()},"missing":sorted(k for k,v in keys.items() if not v),"usable_without_revalidation":False}
    if key == "patrimony_bundle":
        ids=_arr(p,"record_ids",200); depth=max(0,min(3,int(p.get("depth",1)))); records={}; refs=set(); frontier=[(x,0) for x in ids]
        while frontier and len(records)<500:
            rid,d=frontier.pop(0)
            if rid in records: continue
            kind,rec=_node(ctx,rid); records[rid]={"id":rid,"kind":kind,"record":rec}
            if d>=depth: continue
            for e in _edges(ctx,rid,200):
                other=e.get("object_id") if e.get("subject_id")==rid else e.get("subject_id")
                if other and other not in records: frontier.append((other,d+1))
        for rid in records:
            for e in _edges(ctx,rid,200):
                other=e.get("object_id") if e.get("subject_id")==rid else e.get("subject_id")
                if other and other not in records: refs.add(other)
        digest=_sha(records); return {"record_type":"patrimony_bundle_v033","records":list(records.values()),"external_reference_ids":sorted(refs),"depth":depth,"content_sha256":digest,"bundle_complete":not refs and not frontier,"deleted_or_merged":False}
    if key == "patrimony_restore":
        bundle=_obj(p,"bundle"); ifaces=bundle.get("records",[]); restored=[]; existing=[]; conflicts=[]
        expected_hash = _sha({x.get("id"): {"id":x.get("id"),"kind":x.get("kind"),"record":x.get("record")} for x in ifaces if isinstance(x, dict)})
        if expected_hash != bundle.get("content_sha256"):
            return {"status":"BLOCKED","reason":"bundle_content_hash_mismatch","restored_ids":[],"already_identical_ids":[],"conflict_ids":[],"bundle_hash_verified":False}
        for item in ifaces:
            if not isinstance(item,dict) or not isinstance(item.get("record"),dict): continue
            rid=item.get("id"); rec=item["record"]
            if not rid or rec.get("id") != rid:
                conflicts.append(rid or "missing_id"); continue
            try:
                old=_node(ctx,rid)[1]
                (existing if _sha(old)==_sha(rec) else conflicts).append(rid)
            except ValueError:
                rec=dict(rec); rec["id"]=rid; ctx.store.put_node(rec,item.get("kind","restored_patrimony_record_v033")); restored.append(rid)
        return {"status":"RESTORED" if restored else "VERIFIED_NOOP" if not conflicts else "PARTIAL_CONFLICT","restored_ids":restored,"already_identical_ids":existing,"conflict_ids":conflicts,"bundle_hash_verified":True,"edges_restored":False}

    raise ValueError(f"unimplemented operation key: {key}")


def _cycle_nodes(graph: dict) -> list:
    cycles=[]; steps=0; budget=30000
    for start in list(graph)[:100]:
        todo=[(start,[start])]
        while todo and steps<budget and len(cycles)<1000:
            node,path=todo.pop()
            steps += 1
            if len(path)>20: continue
            for nxt in graph.get(node,[]) or []:
                if isinstance(nxt,(tuple,list)): nxt=nxt[0]
                if nxt==start and len(path)>1: cycles.append(path+[start])
                elif nxt not in path: todo.append((nxt,path+[nxt]))
    unique={_json(x):x for x in cycles}
    return list(unique.values())[:500]


def install_functional_expansion_v033(engine, registry) -> None:
    for family, key, name, description, contract in OPERATIONS:
        def handler(ctx, payload, _key=key):
            if not isinstance(payload, dict): raise ValueError("capability payload must be an object")
            return _dispatch(_key, ctx, payload, registry)
        inputs, outputs = contract.split(" | ", 1)
        registry.register(CapabilityDescriptor(name=name, version="0.33", description=description,
            inputs=[x.strip() for x in inputs.split(",")], outputs=[x.strip() for x in outputs.split(",")]), handler)
