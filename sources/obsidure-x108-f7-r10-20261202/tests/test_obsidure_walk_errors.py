import os

from periphery.agents import obsidure_readonly_audit as audit


def test_walk_error_forces_incomplete(tmp_path, monkeypatch):
    (tmp_path / "valid.py").write_text(
        "value = 42\n", encoding="utf-8"
    )

    real_walk = os.walk

    def failing_walk(top, *, followlinks=False, onerror=None):
        assert onerror is not None
        yield from real_walk(
            top, followlinks=followlinks, onerror=onerror
        )
        onerror(PermissionError("simulated inaccessible directory"))

    monkeypatch.setattr(audit.os, "walk", failing_walk)

    result = audit.audit_python_workspace(tmp_path)

    assert result["files_inspected"] == 1
    assert result["finding_status"] == "CLEAN"
    assert result["status"] == "INCOMPLETE"
    assert "DISCOVERY_INCOMPLETE" in result["limitations"]
    assert "WALK_ERROR:PermissionError" in result["limitations"]
