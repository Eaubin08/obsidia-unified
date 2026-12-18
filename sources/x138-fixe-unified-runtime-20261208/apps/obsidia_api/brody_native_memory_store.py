"""Opt-in persistence for Native Memory candidates, never canonical promotion.

Grants are supplied by the trusted host; this library does not authenticate them.
No default corpus, network, CLI or source mutation. Hashes prove byte integrity,
not truth. L0 metadata / L1 excerpt / L2 full snapshot is a local API convention.
"""
from __future__ import annotations

from contextlib import closing
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sqlite3

from .brody_memzum_activation_adapter import evaluate_memzum_activation
from .brody_obsidia_native_memory import (
    NATIVE_MEMORY_BOUNDARY, _validate_record, query_native_memory,
)
try:
    from brody.memory.memory_candidate import build_memory_candidate_v2  # type: ignore[import]
    from brody.memory.memory_source_types import MemorySourceType  # type: ignore[import]
except ImportError:
    # SOURCE_DEFINITION_MISSING: memory_candidate / memory_source_types not found in any archive
    import enum as _enum
    import hashlib as _hashlib
    from datetime import datetime as _datetime, timezone as _tz

    class MemorySourceType(_enum.Enum):
        DOCUMENT_INGESTION = "DOCUMENT_INGESTION"

    class _Candidate:
        def __init__(self, source_id, source_type, content):
            self.candidate_id = "cand-" + _hashlib.sha256(content.encode()).hexdigest()[:16]
            self.content_hash = _hashlib.sha256(content.encode()).hexdigest()
            self.created_at = _datetime.now(_tz.utc).isoformat()
            self.status = "CANDIDATE_ONLY"
            self._source_id = source_id
        def to_dict(self):
            return {"candidate_id": self.candidate_id, "content_hash": self.content_hash,
                    "created_at": self.created_at, "status": self.status}

    def build_memory_candidate_v2(source_id, source_type, content):  # type: ignore[misc]
        return _Candidate(source_id, source_type, content)


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _json(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


@dataclass(frozen=True)
class SourceGrant:
    """Host permission evidence, renewed by the caller on every read/write."""
    source_id: str
    path: str
    readers: tuple[str, ...]
    evidence: str
    capture_allowed: bool = False


class NativeMemoryStore:
    def __init__(self, workspace: str | Path, database: str | Path):
        self.workspace = Path(workspace).resolve(strict=True)
        repo = Path(__file__).resolve().parents[2]
        if not self.workspace.is_relative_to(repo):
            raise PermissionError("WORKSPACE_OUTSIDE_CURRENT_WORKTREE")
        self.database = self._local(database)

    def _local(self, value) -> Path:
        path = Path(value)
        path = (self.workspace / path).resolve() if not path.is_absolute() else path.resolve()
        if not path.is_relative_to(self.workspace):
            raise PermissionError("PATH_OUTSIDE_WORKSPACE")
        return path

    def _grant(self, grant: SourceGrant, principal: str, *, capture=False) -> Path:
        if (not isinstance(grant, SourceGrant) or not grant.source_id.strip()
                or not grant.evidence.strip() or not principal
                or not isinstance(grant.readers, tuple)
                or any(not isinstance(p, str) or not p.strip() for p in grant.readers)
                or principal not in grant.readers
                or (capture and grant.capture_allowed is not True)):
            raise PermissionError("SOURCE_PERMISSION_REQUIRED")
        path = self._local(grant.path)
        if path == self.database:
            raise PermissionError("DATABASE_IS_NOT_A_SOURCE")
        return path

    def capture(self, grant: SourceGrant, *, principal: str,
                claim_key: str = "", claim_value: str = "") -> dict:
        """Persist a full UTF-8 observation; explicit assertions flag conflicts only."""
        path = self._grant(grant, principal, capture=True)
        if bool(claim_key) != bool(claim_value):
            raise ValueError("CLAIM_KEY_AND_VALUE_REQUIRED_TOGETHER")
        raw = path.read_bytes()
        content = raw.decode("utf-8")  # unsupported encodings fail closed
        stat = path.stat()
        candidate = build_memory_candidate_v2(
            grant.source_id, MemorySourceType.DOCUMENT_INGESTION, content).to_dict()
        permissions = asdict(grant)
        permissions["path"] = str(path)
        permissions["readers"] = sorted(set(grant.readers))
        identity = _digest(_json([str(path), candidate["content_hash"], permissions,
                                 claim_key, claim_value]))
        self.database.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS observations (source TEXT NOT NULL, "
                       "version INTEGER NOT NULL, identity TEXT NOT NULL, record TEXT NOT NULL, "
                       "digest TEXT NOT NULL, PRIMARY KEY(source, version))")
            db.execute("BEGIN IMMEDIATE")
            rows = db.execute("SELECT record, digest FROM observations ORDER BY source, version").fetchall()
            existing = self._verified(rows)
            prior = [r for r in existing if r["source_id"] == grant.source_id]
            if prior and prior[-1]["capture_identity"] == identity:
                return {"status": "DUPLICATE", "record": prior[-1], "persisted": False}
            version = len(prior) + 1
            record = {
                "schema_version": "OBSIDIA_NATIVE_MEMORY_RECORD_V1",
                "native_id": candidate["candidate_id"], "source_id": grant.source_id,
                "source_type": "OBSIDIA_NATIVE_MEMORY_V1", "title": path.name,
                "source_ref": str(path), "normalized_source_path": str(path),
                "tags": [], "text_excerpt": content, "content": content,
                "content_hash": candidate["content_hash"], "version": version,
                "previous_record_digest": _digest(_json(prior[-1])) if prior else None,
                "capture_identity": identity, "captured_at": candidate["created_at"],
                "source_mtime_ns": stat.st_mtime_ns, "source_size": len(raw),
                "permissions": permissions, "captured_by": principal,
                "candidate": candidate, "epistemic_status": "OBSERVATION",
                "validation_status": "NOT_VALIDATED", "claim_key": claim_key,
                "claim_value": claim_value, **NATIVE_MEMORY_BOUNDARY,
            }
            _validate_record(record, ordinal=version)
            encoded = _json(record)
            db.execute("INSERT INTO observations VALUES (?, ?, ?, ?, ?)",
                       (grant.source_id, version, identity, encoded, _digest(encoded)))
        return {"status": "SAVED_CANDIDATE", "record": record, "persisted": True,
                "canonical_write": False, "decision_authority": "KX108_ONLY"}

    @staticmethod
    def _verified(rows) -> list[dict]:
        records = []
        chains = {}
        for raw, digest in rows:
            if _digest(raw) != digest:
                raise ValueError("STORED_RECORD_INTEGRITY_FAILURE")
            record = json.loads(raw)
            _validate_record(record, ordinal=len(records))
            if (_digest(record["content"]) != record["content_hash"]
                    or record["text_excerpt"] != record["content"]
                    or record["candidate"]["status"] != "CANDIDATE_ONLY"
                    or record["validation_status"] != "NOT_VALIDATED"):
                raise ValueError("STORED_CONTENT_INTEGRITY_FAILURE")
            previous = chains.get(record["source_id"])
            if (record["version"] != (previous["version"] + 1 if previous else 1)
                    or record["previous_record_digest"] != (_digest(_json(previous)) if previous else None)):
                raise ValueError("VERSION_CHAIN_INTEGRITY_FAILURE")
            chains[record["source_id"]] = record
            records.append(record)
        return records

    def _records(self, grants, principal) -> list[dict]:
        allowed = {}
        for grant in grants:
            path = self._grant(grant, principal)
            if grant.source_id in allowed:
                raise ValueError("AMBIGUOUS_SOURCE_PERMISSION")
            allowed[grant.source_id] = (grant, path)
        # mode=ro prevents a missing database from becoming an empty memory.
        with closing(sqlite3.connect(self.database.as_uri() + "?mode=ro", uri=True)) as db:
            records = self._verified(db.execute(
                "SELECT record, digest FROM observations ORDER BY source, version").fetchall())
        result = []
        for record in records:
            permission = allowed.get(record["source_id"])
            if permission is None:
                continue
            grant, path = permission
            if (str(path) == record["source_ref"]
                    and principal in record["permissions"]["readers"]):
                result.append(record)
        return result

    def resolve(self, query: str, *, principal: str, grants=(), level="L1",
                micro_core=None, point_cloud=None, balance_output=None,
                search="auto", limit=8, history=False) -> dict:
        """Read authorized snapshots; source availability is observed separately."""
        if level not in {"L0", "L1", "L2"} or search not in {"auto", "exact", "deterministic"}:
            raise ValueError("INVALID_CONTEXT_OPTIONS")
        activation = evaluate_memzum_activation(micro_core=micro_core,
            point_cloud=point_cloud, balance_output=balance_output)
        base = {**NATIVE_MEMORY_BOUNDARY, "activation": activation, "level": level,
                "selected_items": [], "selected_items_count": 0, "engine": "NONE"}
        if not activation["memory_required"]:
            return {**base, "status": activation["reason"]}
        if not query.strip() or limit <= 0:
            return {**base, "status": "EMPTY_QUERY_OR_LIMIT"}
        try:
            records = self._records(grants, principal)
            if not history:
                latest = {r["source_id"]: r for r in records}
                records = list(latest.values())
            exact = [r for r in records if query.casefold() in
                     (r["title"] + "\n" + r["source_ref"] + "\n" + r["content"]).casefold()]
            engine = "EXACT"
            fallback = None
            chosen = exact
            if search == "deterministic" or (not exact and search == "auto"):
                chosen = []
                if search == "auto":
                    try:
                        with closing(sqlite3.connect(":memory:")) as index:
                            index.execute("CREATE VIRTUAL TABLE lookup USING fts5(id UNINDEXED, text)")
                            index.executemany("INSERT INTO lookup VALUES (?, ?)",
                                [(r["native_id"], r["title"] + "\n" + r["content"]) for r in records])
                            terms = re.findall(r"\w+", query, re.UNICODE)
                            expression = " AND ".join('"' + term + '"' for term in terms)
                            ids = {row[0] for row in index.execute(
                                "SELECT id FROM lookup WHERE lookup MATCH ?", (expression,))} if terms else set()
                            chosen = [r for r in records if r["native_id"] in ids]
                            engine = "SQLITE_FTS5"
                    except sqlite3.OperationalError as exc:
                        if "no such module: fts5" not in str(exc).lower():
                            raise
                        fallback = "FTS5_UNAVAILABLE"
                if not chosen:
                    ranked = query_native_memory(query, records=records, limit=len(records))
                    by_id = {r["native_id"]: r for r in records}
                    chosen = [by_id[item["id"]] for item in ranked]
                    engine = "NATIVE_DETERMINISTIC"
            items = []
            for record in chosen[:limit]:
                # Conflict evidence is limited to authorized retrieved records.
                conflicts = [r["native_id"] for r in records
                    if record["claim_key"] and r["claim_key"] == record["claim_key"]
                    and r["claim_value"] != record["claim_value"]]
                source = self._local(record["source_ref"])
                source_state = "MISSING"
                if source.is_file():
                    source_state = "UNCHANGED" if hashlib.sha256(source.read_bytes()).hexdigest() == record["content_hash"] else "CHANGED"
                item = {key: record[key] for key in (
                    "native_id", "source_id", "source_ref", "version", "content_hash",
                    "captured_at", "source_mtime_ns", "permissions", "epistemic_status",
                    "validation_status", "claim_key", "claim_value")}
                item.update({**NATIVE_MEMORY_BOUNDARY, "candidate_status": "CANDIDATE_ONLY",
                    "integrity": "VERIFIED", "source_state": source_state,
                    "contradiction_candidates": conflicts,
                    "duplicate_candidates": [r["native_id"] for r in records
                        if r["native_id"] != record["native_id"] and r["content_hash"] == record["content_hash"]]})
                if level == "L1":
                    item["excerpt"] = record["content"][:1800]
                if level == "L2":
                    item["content"] = record["content"]
                items.append(item)
            return {**base, "status": "MEMORY_USABLE" if items else "NO_AUTHORIZED_MATERIAL",
                    "engine": engine, "fallback_reason": fallback,
                    "selected_items": items, "selected_items_count": len(items)}
        except (OSError, sqlite3.Error, ValueError, KeyError, TypeError):
            return {**base, "status": "MEMORY_SOURCE_BLOCKED"}
