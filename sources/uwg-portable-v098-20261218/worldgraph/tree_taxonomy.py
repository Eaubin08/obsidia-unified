"""Versioned, non-decisional historical Tree34 data and UWG membership links.

This module stores source-backed taxonomy records in UWG's existing graph. It
does not implement or execute donor cognitive engines or activation scoring.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .contracts import CapabilityDescriptor, RelationRecord, SourceRecord, stable_identifier, utc_now


ROOT = Path(__file__).resolve().parents[1]
BUNDLE_PATH = ROOT / "artifacts/v0.29/HISTORICAL_TREE34_SOURCE_BUNDLE_V0.29.json"
RUNTIME_VARIANT_PATH = ROOT / "artifacts/v0.29/TREE34_RUNTIME_REGISTRY_VARIANT_V0.29.json"
REPOSITORY = "Eaubin08/obsidia-x108-proofs"
COMMIT = "48f0c2fbcfe097c213b2783bc7b4d0fba78e6621"
CANON_DIR = "periphery/OBSIDIA_MMONDE_REVERSE_OS_34ARBRES_AGENTS_P2PLUS_V1/04_ARBRES_34_TENSOR_MATRIX"

CATEGORIES = [
    ("I", "Arbres Fondamentaux", ["01", "02", "03", "04", "05"]),
    ("II", "Arbres Cognitifs", ["06", "07", "08", "09", "10"]),
    ("III", "Arbres de Connaissance", ["11", "12", "13", "14", "15"]),
    ("IV", "Arbres Relationnels & Sociaux", ["16", "17", "18", "19"]),
    ("V", "Arbres d’Action & de Transformation", ["20", "21", "22"]),
    ("VI", "Arbres Temporels & Mémoriels", ["23", "24", "25"]),
    ("VII", "Arbres Méta-Structurels", ["26", "27", "28", "29"]),
    ("VIII", "Arbres liés à Obsidia / AGI", ["30", "31", "32", "33", "34"]),
]


def _source(ctx, *, uri: str, title: str, source_id: str, source_type: str,
            domain: str, metadata: dict[str, Any], provider: str = "Obsidia historical repository",
            source_role: str = "primary") -> str:
    existing = ctx.store.get_node(source_id)
    record = SourceRecord(
        id=source_id, uri=uri, media_type="text/plain", title=title,
        content_hash="", allowed=True, status="historical_reference",
        domain=domain, source_type=source_type, declared_reliability="source_attributed",
        metadata={**metadata, "content_hash_not_claimed": True, "read_only_source": True},
        access_conditions={"use": "read-only historical reference", "redistribution": "not performed"},
        extraction_status="source_reference_recorded", extraction_limits=[
            "Source claims are preserved with provenance and are not independently validated by this import."
        ], provenance_status="observed_read", provider=provider,
        source_role=source_role, independence_group=provider, provenance_uncertainty=0.1,
    ).model_dump()
    if existing:
        return source_id
    ctx.store.put_node(record, "source")
    return source_id


def install_tree_taxonomy(engine, registry) -> None:
    def import_tree34(ctx, payload):
        if not BUNDLE_PATH.is_file() or not RUNTIME_VARIANT_PATH.is_file():
            raise FileNotFoundError("the pinned Tree34 source bundle and runtime variant must both exist")
        bundle = json.loads(BUNDLE_PATH.read_text(encoding="utf-8"))
        runtime = json.loads(RUNTIME_VARIANT_PATH.read_text(encoding="utf-8"))
        if bundle.get("canonical_repository", {}).get("commit") != COMMIT:
            raise ValueError("unexpected canonical Tree34 source commit")
        trees = bundle.get("trees", [])
        runtime_trees = runtime.get("trees", [])
        if len(trees) != 34 or len({t.get("id") for t in trees}) != 34:
            raise ValueError("canonical Tree34 registry must contain 34 unique two-digit identities")
        if len(runtime_trees) != 34 or len({t.get("id") for t in runtime_trees}) != 34:
            raise ValueError("runtime Tree34 variant must contain 34 unique identities")
        if any(not t.get("documentary_definition") for t in trees):
            raise ValueError("all 34 documentary definitions must be present before import")
        if sum(len(ids) for _, _, ids in CATEGORIES) != 34:
            raise ValueError("category membership map must cover exactly 34 tree IDs")

        canon_uri = f"https://github.com/{REPOSITORY}/blob/{COMMIT}/{CANON_DIR}/arbres_34.canon.json"
        doc_id = bundle["primary_document"]["google_doc_id"]
        doc_uri = f"https://docs.google.com/document/d/{doc_id}/"
        image_uri = f"https://github.com/{REPOSITORY}/blob/{COMMIT}/{CANON_DIR}/arbres_34.raw_image.json"
        diff_uri = f"https://github.com/{REPOSITORY}/blob/{COMMIT}/{CANON_DIR}/arbres_34.diff.json"
        mapper_path = "periphery/brody_memory_readonly/taxonomy_mapper_34_8_readonly/brody_taxonomy_mapper_34_8_readonly_v1_6_4d.py"
        runtime_path = "periphery/cognitive_trees/tree_registry.py"
        contract_path = "specs/04_AGI_TREE34_FLUX/TREE34_NON_DECISION_CONTRACT_SPEC.md"
        audit_path = "docs/runtime/OBSIDIA_F5A_34_TREES_FORMAL_AUDIT_REPORT_20260527_214458.md"

        doc_source = _source(ctx, uri=doc_uri, title=bundle["primary_document"]["title"],
            source_id=stable_identifier("uwg.source.reference", doc_uri, bundle["primary_document"]["revision_id"]),
            source_type="historical_documentary_nomenclature", domain="historical_cognitive_architecture",
            metadata={"document_id": doc_id, "revision_id": bundle["primary_document"]["revision_id"],
                      "content_role": "34 documentary definitions", "claims_are_runtime_proof": False},
            provider="Founder-provided Google document")
        canon_source = _source(ctx, uri=canon_uri, title="Tree34 canonical documentary registry at pinned commit",
            source_id=stable_identifier("uwg.source.reference", canon_uri, bundle["canonical_repository"]["registry_blob_sha"]),
            source_type="versioned_tree_registry", domain="historical_cognitive_architecture",
            metadata={"commit": COMMIT, "git_blob_sha": bundle["canonical_repository"]["registry_blob_sha"],
                      "registry_status": "provisional_canonical_source_per_reconciliation_file", "tree_count": 34})
        image_source = _source(ctx, uri=image_uri, title="Tree34 transcription from raw image, preserved variant",
            source_id=stable_identifier("uwg.source.reference", image_uri, bundle["raw_image_variant"]["blob_sha"]),
            source_type="historical_raw_image_transcription", domain="historical_cognitive_architecture",
            metadata={"commit": COMMIT, "git_blob_sha": bundle["raw_image_variant"]["blob_sha"],
                      "entry_count": len(bundle["raw_image_variant"]["raw_entries"]), "human_validation_required": True})
        diff_source = _source(ctx, uri=diff_uri, title="Tree34 canonical versus raw-image reconciliation record",
            source_id=stable_identifier("uwg.source.reference", diff_uri, bundle["reconciliation"]["blob_sha"]),
            source_type="historical_reconciliation", domain="historical_cognitive_architecture",
            metadata={"commit": COMMIT, "git_blob_sha": bundle["reconciliation"]["blob_sha"],
                      "status": bundle["reconciliation"].get("status"), "image_entry_count": 41,
                      "canonical_registry_count": 34})
        mapper_uri = f"https://github.com/{REPOSITORY}/blob/{COMMIT}/{mapper_path}"
        mapper_source = _source(ctx, uri=mapper_uri, title="Read-only Tree34 to eight-category mapper",
            source_id=stable_identifier("uwg.source.reference", mapper_uri, COMMIT),
            source_type="read_only_taxonomy_mapping_contract", domain="historical_cognitive_architecture",
            metadata={"commit": COMMIT, "scope": "readonly periphery mapper", "memory_authority": False,
                      "memory_decision": False, "decision_authority": "KX108_ONLY"})
        runtime_uri = f"https://github.com/{REPOSITORY}/blob/{COMMIT}/{runtime_path}"
        runtime_source = _source(ctx, uri=runtime_uri, title="Separate historical cognitive-tree runtime registry",
            source_id=stable_identifier("uwg.source.reference", runtime_uri, COMMIT),
            source_type="historical_runtime_registry_reference", domain="historical_cognitive_architecture",
            metadata={"commit": COMMIT, "variant_file": "TREE34_RUNTIME_REGISTRY_VARIANT_V0.29.json",
                      "runtime_domains": runtime.get("runtime_domains", []),
                      "activation_contract_not_executed": True})
        contract_uri = f"https://github.com/{REPOSITORY}/blob/{COMMIT}/{contract_path}"
        contract_source = _source(ctx, uri=contract_uri, title="Tree34 non-decision contract",
            source_id=stable_identifier("uwg.source.reference", contract_uri, COMMIT),
            source_type="non_decision_contract_reference", domain="historical_cognitive_architecture",
            metadata={"commit": COMMIT, "status": "SOURCE_ORGANIZED; DOC_ONLY per source contract",
                      "context_only": True, "decision_authority": "KX108_ONLY", "act": False})
        audit_uri = f"https://github.com/{REPOSITORY}/blob/{COMMIT}/{audit_path}"
        audit_source = _source(ctx, uri=audit_uri, title="Historical F5A Tree34 formal audit report",
            source_id=stable_identifier("uwg.source.reference", audit_uri, COMMIT),
            source_type="historical_audit_report", domain="historical_cognitive_architecture",
            metadata={"commit": COMMIT, "report_claims": "periphery cognitive_trees components and historical test totals",
                      "tests_rerun_in_uwg": False})

        registry_id = stable_identifier("uwg.tree34.registry", REPOSITORY, COMMIT, "canonical-documentary")
        ctx.store.put_node({"id": registry_id, "record_type": "versioned_taxonomy_registry",
            "name": "Tree34 canonical documentary registry", "repository": REPOSITORY,
            "commit": COMMIT, "canonical_registry_path": f"{CANON_DIR}/arbres_34.canon.json",
            "definition_document_id": doc_id, "definition_document_revision": bundle["primary_document"]["revision_id"],
            "tree_count": 34, "category_count": 8, "status": "source_attributed_historical_registry",
            "provisional_canonical_source": True,
            "source_ids": [doc_source, canon_source, diff_source, mapper_source, contract_source],
            "decision_authority": "KX108_ONLY", "tree_decision_authority": False,
            "activation_scoring_performed": False, "created_at": utc_now()}, "taxonomy_registry")
        runtime_registry_id = stable_identifier("uwg.tree34.registry", REPOSITORY, COMMIT, "cognitive-trees-runtime-variant")
        ctx.store.put_node({"id": runtime_registry_id, "record_type": "versioned_taxonomy_registry_variant",
            "name": "cognitive_trees runtime-registry variant", "repository": REPOSITORY,
            "commit": COMMIT, "path": runtime_path, "tree_count": 34,
            "domain_count": len(runtime.get("runtime_domains", [])),
            "domains": runtime.get("runtime_domains", []), "status": "preserved_separately",
            "contract": runtime.get("contract", {}), "source_ids": [runtime_source, audit_source, contract_source],
            "activation_scoring_performed": False, "created_at": utc_now()}, "taxonomy_registry_variant")
        raw_registry_id = stable_identifier("uwg.tree34.registry", REPOSITORY, COMMIT, "raw-image-transcription")
        raw_entries = bundle["raw_image_variant"]["raw_entries"]
        ctx.store.put_node({"id": raw_registry_id, "record_type": "versioned_taxonomy_registry_variant",
            "name": "Tree34 raw-image transcription variant", "repository": REPOSITORY,
            "commit": COMMIT, "path": f"{CANON_DIR}/arbres_34.raw_image.json",
            "entry_count": len(raw_entries), "entries": raw_entries, "status": "needs_human_validation",
            "automatically_merged": False, "source_ids": [image_source, diff_source], "created_at": utc_now()},
            "taxonomy_registry_variant")

        tree_map = {t["id"]: t for t in trees}
        runtime_map = {t["id"]: t for t in runtime_trees}
        category_for_tree = {}
        category_ids = {}
        for category_id, name, tree_ids in CATEGORIES:
            node_id = stable_identifier("uwg.tree34.category", REPOSITORY, COMMIT, category_id)
            category_ids[category_id] = node_id
            ctx.store.put_node({"id": node_id, "record_type": "versioned_taxonomy_category",
                "taxonomy_registry_id": registry_id, "category_id": category_id, "name": name,
                "tree_ids": tree_ids, "source_ids": [mapper_source], "epistemic_status": "asserted_in_source"},
                "taxonomy_category")
            for tree_id in tree_ids:
                if tree_id in category_for_tree:
                    raise ValueError(f"tree {tree_id} belongs to more than one canonical category")
                category_for_tree[tree_id] = (category_id, name)

        created = {"canonical_trees": 0, "runtime_entries": 0, "category_nodes": len(CATEGORIES),
                   "category_relations": 0, "registry_correspondence_relations": 0,
                   "raw_image_variant_entries": len(raw_entries), "membership_intensities": 0}
        for tree_id, item in tree_map.items():
            category_id, category_name = category_for_tree[tree_id]
            canonical_tree_id = stable_identifier("uwg.tree34.identity", REPOSITORY, COMMIT, "canonical-documentary", tree_id)
            ctx.store.put_node({"id": canonical_tree_id, "record_type": "historical_taxonomy_tree",
                "taxonomy_registry_id": registry_id, "tree_id": tree_id, "name": item["name"],
                "documentary_definition": item["documentary_definition"],
                "definition_source_locator": item.get("documentary_locator"),
                "canonical_family": item.get("family"), "category_id": category_id,
                "category_name": category_name, "source_tree_folder": item.get("folder"),
                "provisional_canonical_identity": True, "needs_human_validation": item.get("needs_human_validation"),
                "non_decision": True, "decision_authority": "KX108_ONLY",
                "activation_intensity": None, "calibration_method": None,
                "source_ids": [doc_source, canon_source, mapper_source, contract_source],
                "epistemic_status": "asserted_in_source", "created_at": utc_now()}, "taxonomy_tree")
            created["canonical_trees"] += 1
            relation = RelationRecord(id=stable_identifier("uwg.tree34.category_membership", canonical_tree_id, category_ids[category_id], registry_id),
                subject_id=canonical_tree_id, object_id=category_ids[category_id],
                participants=[canonical_tree_id, category_ids[category_id]], predicate="MEMBER_OF_VERSIONED_TREE_CATEGORY",
                semantic={"taxonomy_registry_id": registry_id, "category_id": category_id,
                          "relationship_basis": "canonical mapper's explicit tree_ids list"},
                epistemic_status="asserted_in_source", uncertainty=0.0,
                provenance_ids=[canon_source, mapper_source],
                context={"decision_authority": "KX108_ONLY", "weight": None, "activation": None})
            ctx.store.put_edge(relation); created["category_relations"] += 1

            ritem = runtime_map[tree_id]
            runtime_entry_id = stable_identifier("uwg.tree34.identity", REPOSITORY, COMMIT, "runtime-registry", tree_id)
            ctx.store.put_node({"id": runtime_entry_id, "record_type": "historical_runtime_tree_entry",
                "taxonomy_registry_id": runtime_registry_id, "tree_id": tree_id, "name": ritem["name"],
                "runtime_domain": ritem["runtime_domain"], "partial_compilation_reported": ritem["partial_compilation"],
                "source_ids": [runtime_source, audit_source, contract_source],
                "non_decision": True, "decision_authority": "KX108_ONLY",
                "activation_intensity": None, "activation_executed": False,
                "epistemic_status": "asserted_in_source", "created_at": utc_now()}, "taxonomy_tree_variant_entry")
            created["runtime_entries"] += 1
            alignment = RelationRecord(id=stable_identifier("uwg.tree34.registry_correspondence", canonical_tree_id, runtime_entry_id),
                subject_id=canonical_tree_id, object_id=runtime_entry_id,
                participants=[canonical_tree_id, runtime_entry_id], predicate="SAME_ID_NAME_ACROSS_VERSIONED_REGISTRIES",
                semantic={"tree_id": tree_id, "name_matches": item["name"] == ritem["name"],
                          "identity_merge": False, "canonical_family": item.get("family"),
                          "runtime_domain": ritem["runtime_domain"]},
                epistemic_status="candidate", uncertainty=0.15,
                compatibility_conditions=["Keep documentary family and runtime domain as separate classification schemes.",
                                          "Matching number and label is a correspondence candidate, not an instruction to merge records."],
                provenance_ids=[canon_source, runtime_source],
                context={"both_registries_versioned": True, "identity_merge": False,
                         "decision_authority": "KX108_ONLY"})
            ctx.store.put_edge(alignment); created["registry_correspondence_relations"] += 1

        return {"status": "IMPORTED_VERSIONED_TREE34_DATA", "registry_id": registry_id,
            "runtime_registry_variant_id": runtime_registry_id, "raw_image_variant_id": raw_registry_id,
            "source_ids": [doc_source, canon_source, image_source, diff_source, mapper_source, runtime_source, contract_source, audit_source],
            "counts": created, "categories": len(CATEGORIES), "decision_authority": "KX108_ONLY",
            "activation_and_tree_scoring_executed": False, "raw_image_variants_merged": False}

    def record_membership(ctx, payload):
        object_id = str(payload.get("object_id", "")).strip()
        tree_id = str(payload.get("tree_id", "")).zfill(2)
        justification = str(payload.get("justification", "")).strip()
        source_ids = list(dict.fromkeys(str(x) for x in payload.get("source_ids", []) if str(x).strip()))
        if not object_id or not ctx.store.get_node(object_id):
            raise ValueError("object_id must resolve to one existing canonical UWG node")
        tree = ctx.store.get_node(stable_identifier("uwg.tree34.identity", REPOSITORY, COMMIT, "canonical-documentary", tree_id))
        if not tree or tree.get("record_type") != "historical_taxonomy_tree":
            raise ValueError("tree_id must resolve in the imported pinned Tree34 registry")
        if not justification:
            raise ValueError("a source-grounded justification is required for every membership")
        if not source_ids or any(ctx.store.node_kind(sid) != "source" for sid in source_ids):
            raise ValueError("source_ids must refer to existing canonical source records")
        if payload.get("intensity") is not None or payload.get("weight") is not None:
            raise ValueError("no intensity or weight calibration method is registered; omit these fields")
        status = str(payload.get("epistemic_status", "candidate"))
        if status not in {"candidate", "asserted_in_source", "historical_doctrine"}:
            raise ValueError("membership status must preserve candidate or attributed-doctrine scope")
        membership_context = payload.get("membership_context", {})
        if not isinstance(membership_context, dict):
            raise ValueError("membership_context must be an object")
        relation_id = stable_identifier("uwg.tree34.object_membership", object_id, tree["id"], registry_id_for(tree),
                                        justification, json.dumps(membership_context, sort_keys=True, ensure_ascii=False))
        edge = RelationRecord(id=relation_id, subject_id=object_id, object_id=tree["id"],
            participants=[object_id, tree["id"]], predicate="HAS_VERSIONED_COGNITIVE_TREE_MEMBERSHIP",
            semantic={"taxonomy_registry_id": tree.get("taxonomy_registry_id"),
                      "tree_id": tree.get("tree_id"), "category_id": tree.get("category_id"),
                      "justification": justification, "membership_context": membership_context,
                      "intensity": None, "weight": None, "calibration_method": None},
            epistemic_status=status, uncertainty=0.35 if status == "candidate" else 0.2,
            provenance_ids=source_ids,
            compatibility_conditions=["Membership is descriptive context only and conveys no decision authority.",
                                      "Do not infer a quantitative intensity without a separately registered calibration method."],
            context={"taxonomy_commit": COMMIT, "identity_preserved": True,
                     "decision_authority": "KX108_ONLY", "tree_can_decide": False,
                     "intensity_assigned": False, "context": membership_context})
        ctx.store.put_edge(edge)
        return {"status": "MEMBERSHIP_RECORDED", "relation_id": relation_id,
            "object_id": object_id, "tree_id": tree.get("tree_id"), "taxonomy_registry_id": tree.get("taxonomy_registry_id"),
            "epistemic_status": status, "intensity": None, "decision_authority": "KX108_ONLY"}

    def memberships_for_object(ctx, payload):
        object_id = str(payload.get("object_id", "")).strip()
        if not object_id or not ctx.store.get_node(object_id):
            raise ValueError("object_id must resolve to one existing canonical UWG node")
        rows = ctx.store.db.execute("SELECT payload FROM edges WHERE source=? AND predicate='HAS_VERSIONED_COGNITIVE_TREE_MEMBERSHIP' ORDER BY rowid", (object_id,)).fetchall()
        return {"object_id": object_id, "count": len(rows), "memberships": [json.loads(row[0]) for row in rows],
                "decision_authority": "KX108_ONLY", "quantitative_intensities": 0}

    registry.register(CapabilityDescriptor(name="taxonomy.tree34.import_versioned",
        description="Import the pinned documentary Tree34 registry, definitions, image-transcription variant, categories and separate runtime-registry identities into the shared UWG graph",
        inputs=["pinned local source bundle"], outputs=["versioned taxonomy registries", "34 tree identities", "8 categories", "source-provenance relations"]), import_tree34)
    registry.register(CapabilityDescriptor(name="taxonomy.tree_membership.record",
        description="Record a provenance-backed, non-decisional membership between an existing UWG object and one versioned Tree34 identity; rejects uncalibrated weights",
        inputs=["object_id", "tree_id", "justification", "source_ids", "membership_context"],
        outputs=["provenance-backed membership relation; no intensity"]), record_membership)
    registry.register(CapabilityDescriptor(name="taxonomy.tree_membership.for_object",
        description="Retrieve the versioned Tree34 memberships recorded for one UWG object",
        inputs=["object_id"], outputs=["memberships and provenance"]), memberships_for_object)


def registry_id_for(tree: dict[str, Any]) -> str:
    return str(tree.get("taxonomy_registry_id", ""))
