import stat
from pathlib import Path
from types import SimpleNamespace

from periphery.agents import obsidure_readonly_audit as audit


def test_windows_junction_directory_not_traversed(tmp_path, monkeypatch):
    (tmp_path / "safe.py").write_text("value = 1\n", encoding="utf-8")

    junction = tmp_path / "junction"
    junction.mkdir()
    (junction / "hidden.py").write_text(
        "value = 2\n", encoding="utf-8"
    )

    real_lstat = Path.lstat

    def fake_lstat(self, *args, **kwargs):
        info = real_lstat(self, *args, **kwargs)
        if self == junction:
            return SimpleNamespace(
                st_mode=info.st_mode,
                st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT,
            )
        return info

    monkeypatch.setattr(Path, "lstat", fake_lstat)

    result = audit.audit_python_workspace(tmp_path)

    inspected = {entry["path"] for entry in result["evidence"]}

    assert "safe.py" in inspected
    assert "junction/hidden.py" not in inspected
    assert result["status"] == "INCOMPLETE"
    assert "REPARSE_DIRECTORY_SKIPPED" in result["limitations"]
    assert result["readonly"] is True
    assert result["emits_act"] is False
