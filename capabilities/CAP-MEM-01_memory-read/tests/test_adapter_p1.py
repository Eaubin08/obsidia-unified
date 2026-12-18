"""Adaptateur P1 : lecture seule, sans autorité, échec propre si l'index manque."""
from __future__ import annotations

from pathlib import Path

import adapter_p1 as adapter

INDEX = Path(__file__).resolve().parents[1] / "_obsidia_native_memory" / "OBSIDIA_NATIVE_MEMORY_INDEX_V1" / "obsidia_native_memory_records_v1.jsonl"


def test_status_reports_index_and_proves_no_record_carries_authority():
    s = adapter.memory_status(INDEX)
    assert s["index_found"] is True and s["record_count"] == 3267
    assert s["all_records_non_authoritative"] is True and s["records_with_authority"] == 0
    assert s["read_only"] is True and s["authority"] == "NONE" and s["kernel_authority"] == "KX108_ONLY"


def test_missing_index_fails_cleanly_without_exception(tmp_path):
    s = adapter.memory_status(tmp_path / "absent.jsonl")
    assert s["index_found"] is False and s["record_count"] == 0 and s["error"] == "NATIVE_MEMORY_INDEX_NOT_FOUND"
    assert adapter.search_memory("x108", index_path=tmp_path / "absent.jsonl")["ok"] is False


def test_search_is_bounded_truncated_and_refuses_empty_query():
    r = adapter.search_memory("x108", limit=3, index_path=INDEX)
    assert r["ok"] is True and 1 <= r["count"] <= 3 and all(len(x["excerpt"]) <= adapter.MAX_EXCERPT for x in r["results"])
    assert adapter.search_memory("   ", index_path=INDEX) == {**adapter._envelope(ok=False, reason="QUERY_REQUIRED", results=[])}
    assert adapter.search_memory("x108", limit=9999, index_path=INDEX)["count"] <= 20


def test_adapter_source_has_no_write_network_or_process_surface():
    src = Path(adapter.__file__).read_text(encoding="utf-8")
    for forbidden in ("open(", "write_text", "write_bytes", "socket", "urllib", "requests", "httpx", "subprocess", "os.system", "shutil"):
        assert forbidden not in src, forbidden
