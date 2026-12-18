"""P2-A candidate: append-only relational edges over authorized native observations.

Standalone extension. Does not modify NativeMemoryStore or its observations table.
Graph writes are explicit and never imply promotion or KX108 decisions.
"""
from __future__ import annotations

from contextlib import closing
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
from typing import Any


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _hash(value: str) -> str:
    return sha256(value.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class RelationGrant:
    """Authorization issued by a trusted caller, not by this module."""

    principal: str
    evidence: str
    write_allowed: bool = False


class NativeRelationGraphP2A:
    def __init__(self, memory_store: Any, graph_database: str | Path):
        self.memory_store = memory_store
        self.graph_database = memory_store._local(graph_database)
        if self.graph_database == memory_store.database:
            raise ValueError("GRAPH_DATABASE_MUST_BE_SEPARATE")

    def _authorized(self, principal: str, grants: tuple) -> dict[str, dict]:
        # NativeMemoryStore validates source grants, digest chains and readers.
        records = self.memory_store._records(grants, principal)
        return {r["native_id"]: r for r in records}

    def add_relation(
        self, *, source_id: str, target_id: str, relation_type: str,
        principal: str, grants: tuple, authority: RelationGrant,
        evidence_source_id: str,
    ) -> dict:
        if (not isinstance(authority, RelationGrant)
                or authority.write_allowed is not True
                or authority.principal != principal
                or not authority.evidence.strip()):
            raise PermissionError("RELATION_WRITE_PERMISSION_REQUIRED")
        if (not all(isinstance(v, str) and v.strip() for v in
                    (source_id, target_id, relation_type, principal, evidence_source_id))
                or source_id == target_id):
            raise ValueError("INVALID_RELATION")
        if not relation_type.replace("_", "").isalnum() or relation_type.upper() != relation_type:
            raise ValueError("INVALID_RELATION_TYPE")
        records = self._authorized(principal, grants)
        if (source_id not in records or target_id not in records
                or evidence_source_id not in records):
            raise PermissionError("RELATION_ENDPOINT_OR_EVIDENCE_NOT_AUTHORIZED")
        payload = {
            "schema_version": "OBSIDIA_NATIVE_RELATION_P2A_V1",
            "source_id": source_id,
            "target_id": target_id,
            "relation_type": relation_type,
            "evidence_source_id": evidence_source_id,
            "evidence_digest": records[evidence_source_id]["content_hash"],
            "source_digest": records[source_id]["content_hash"],
            "target_digest": records[target_id]["content_hash"],
            "created_by": principal,
            "grant_evidence": authority.evidence,
            "epistemic_status": "OBSERVATION",
            "validation_status": "NOT_VALIDATED",
            "advisory_only": True,
            "decision_authority": "KX108_ONLY",
        }
        encoded = _canonical(payload)
        relation_id = _hash(encoded)
        self.graph_database.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.graph_database)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("CREATE TABLE IF NOT EXISTS relations ("
                       "relation_id TEXT PRIMARY KEY, payload TEXT NOT NULL, "
                       "digest TEXT NOT NULL)")
            if relation_type == "PRECEDES":
                adjacency: dict[str, set[str]] = {}
                for stored_id, stored_raw, stored_digest in db.execute(
                    "SELECT relation_id, payload, digest FROM relations"
                ):
                    if _hash(stored_raw) != stored_digest or _hash(stored_raw) != stored_id:
                        raise ValueError("RELATION_INTEGRITY_FAILURE")
                    stored = json.loads(stored_raw)
                    if stored.get("relation_type") == "PRECEDES":
                        adjacency.setdefault(stored["source_id"], set()).add(stored["target_id"])
                frontier = [target_id]
                visited: set[str] = set()
                while frontier:
                    current = frontier.pop()
                    if current == source_id:
                        raise ValueError("TEMPORAL_CYCLE_DENIED")
                    if current not in visited:
                        visited.add(current)
                        frontier.extend(adjacency.get(current, ()))
            db.execute("INSERT OR IGNORE INTO relations VALUES (?, ?, ?)",
                       (relation_id, encoded, _hash(encoded)))
            persisted = db.execute("SELECT changes()").fetchone()[0] == 1
        return {"status": "SAVED_CANDIDATE" if persisted else "DUPLICATE",
                "relation_id": relation_id, "persisted": persisted,
                "graph_write": persisted, "canonical_memory_write": False,
                "decision_authority": "KX108_ONLY"}

    def relations(self, *, principal: str, grants: tuple) -> list[dict]:
        records = self._authorized(principal, grants)
        if not self.graph_database.is_file():
            return []
        result = []
        with closing(sqlite3.connect(self.graph_database.as_uri() + "?mode=ro", uri=True)) as db:
            rows = db.execute("SELECT relation_id, payload, digest FROM relations").fetchall()
        for relation_id, raw, digest in rows:
            if _hash(raw) != digest or _hash(raw) != relation_id:
                raise ValueError("RELATION_INTEGRITY_FAILURE")
            data = json.loads(raw)
            if (data.get("schema_version") != "OBSIDIA_NATIVE_RELATION_P2A_V1"
                    or data.get("decision_authority") != "KX108_ONLY"
                    or data.get("advisory_only") is not True
                    or data.get("validation_status") != "NOT_VALIDATED"):
                raise ValueError("RELATION_CONTRACT_FAILURE")
            ids = (data["source_id"], data["target_id"], data["evidence_source_id"])
            if any(i not in records for i in ids):
                continue
            if (records[ids[0]]["content_hash"] != data["source_digest"]
                    or records[ids[1]]["content_hash"] != data["target_digest"]
                    or records[ids[2]]["content_hash"] != data["evidence_digest"]):
                raise ValueError("RELATION_SOURCE_VERSION_MISMATCH")
            result.append({"relation_id": relation_id, **data})
        return result
