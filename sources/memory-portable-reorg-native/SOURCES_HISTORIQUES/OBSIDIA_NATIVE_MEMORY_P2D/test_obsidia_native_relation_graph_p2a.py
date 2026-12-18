from pathlib import Path
import sqlite3

import pytest

from obsidia_native_relation_graph_p2a import NativeRelationGraphP2A, RelationGrant


class MemoryStoreStub:
    def __init__(self, root: Path):
        self.workspace = root
        self.database = root / "memory.sqlite"
        self.records = {
            "a": {"native_id": "a", "content_hash": "hash_a"},
            "b": {"native_id": "b", "content_hash": "hash_b"},
        }

    def _local(self, path):
        result = (self.workspace / path).resolve()
        if not result.is_relative_to(self.workspace.resolve()):
            raise PermissionError("PATH_OUTSIDE_WORKSPACE")
        return result

    def _records(self, grants, principal):
        if principal != "user":
            raise PermissionError("SOURCE_PERMISSION_REQUIRED")
        return [self.records[x] for x in grants]


def _setup(tmp_path):
    return NativeRelationGraphP2A(MemoryStoreStub(tmp_path), "graph.sqlite")


def _add(graph, **overrides):
    args = dict(source_id="a", target_id="b", relation_type="REPORTS_ABOUT",
                principal="user", grants=("a", "b"),
                authority=RelationGrant("user", "explicit test grant", True),
                evidence_source_id="a")
    args.update(overrides)
    return graph.add_relation(**args)


def test_persistence_restart_and_idempotence(tmp_path):
    graph = _setup(tmp_path)
    assert _add(graph)["persisted"] is True
    assert _add(graph)["status"] == "DUPLICATE"
    restarted = _setup(tmp_path)
    result = restarted.relations(principal="user", grants=("a", "b"))
    assert len(result) == 1
    assert result[0]["decision_authority"] == "KX108_ONLY"
    assert result[0]["validation_status"] == "NOT_VALIDATED"


def test_denies_missing_endpoint_and_permission(tmp_path):
    graph = _setup(tmp_path)
    with pytest.raises(PermissionError):
        _add(graph, target_id="missing")
    with pytest.raises(PermissionError):
        _add(graph, authority=RelationGrant("user", "test", False))
    assert not graph.graph_database.exists()


def test_read_requires_grants_and_does_not_write(tmp_path):
    graph = _setup(tmp_path)
    assert graph.relations(principal="user", grants=("a", "b")) == []
    assert not graph.graph_database.exists()
    _add(graph)
    assert graph.relations(principal="user", grants=("a",)) == []
    with pytest.raises(PermissionError):
        graph.relations(principal="intruder", grants=("a", "b"))


def test_digest_tamper_fails_closed(tmp_path):
    graph = _setup(tmp_path)
    _add(graph)
    with sqlite3.connect(graph.graph_database) as db:
        db.execute("UPDATE relations SET payload = ?", ('{"tampered":true}',))
    with pytest.raises(ValueError, match="RELATION_INTEGRITY_FAILURE"):
        graph.relations(principal="user", grants=("a", "b"))


def test_source_digest_change_fails_closed(tmp_path):
    graph = _setup(tmp_path)
    _add(graph)
    graph.memory_store.records["a"]["content_hash"] = "changed"
    with pytest.raises(ValueError, match="RELATION_SOURCE_VERSION_MISMATCH"):
        graph.relations(principal="user", grants=("a", "b"))
