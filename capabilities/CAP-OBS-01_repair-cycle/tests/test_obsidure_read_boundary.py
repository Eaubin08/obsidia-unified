import stat
from pathlib import Path
from types import SimpleNamespace

import pytest

from periphery.agents import obsidure_readonly_audit as audit


def test_reparse_file_blocked_before_open(tmp_path, monkeypatch):
    target = tmp_path / "sample.py"
    target.write_text("x = 1\\n", encoding="utf-8")

    real_lstat = Path.lstat

    def fake_lstat(self, *args, **kwargs):
        info = real_lstat(self, *args, **kwargs)
        if self == target:
            return SimpleNamespace(
                st_mode=info.st_mode,
                st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT,
            )
        return info

    monkeypatch.setattr(Path, "lstat", fake_lstat)

    def forbidden_open(*args, **kwargs):
        raise AssertionError("REPARSE_TARGET_WAS_OPENED")

    monkeypatch.setattr(audit.os, "open", forbidden_open)

    with pytest.raises(ValueError, match="REPARSE_POINT_BLOCKED"):
        audit._read_bounded_regular_file(
            target, tmp_path, audit.MAX_BYTES
        )


def test_file_change_during_read_blocked(tmp_path, monkeypatch):
    target = tmp_path / "sample.py"
    target.write_text("x = 1\\n", encoding="utf-8")

    real_fstat = audit.os.fstat
    call_count = 0

    def changed_fstat(fd):
        nonlocal call_count
        call_count += 1
        info = real_fstat(fd)
        if call_count != 2:
            return info

        return SimpleNamespace(
            st_dev=info.st_dev,
            st_ino=info.st_ino,
            st_size=info.st_size,
            st_mtime_ns=info.st_mtime_ns + 1,
            st_mode=info.st_mode,
            st_file_attributes=getattr(
                info, "st_file_attributes", 0
            ),
        )

    monkeypatch.setattr(audit.os, "fstat", changed_fstat)

    with pytest.raises(ValueError, match="FILE_CHANGED_DURING_READ"):
        audit._read_bounded_regular_file(
            target, tmp_path, audit.MAX_BYTES
        )

    assert call_count == 2
    assert target.read_text(encoding="utf-8") == "x = 1\\n"


def test_normal_read_has_no_mutation(tmp_path):
    target = tmp_path / "sample.py"
    original = b"x = 1\\n"
    target.write_bytes(original)

    result = audit._read_bounded_regular_file(
        target, tmp_path, audit.MAX_BYTES
    )

    assert result == original
    assert target.read_bytes() == original
