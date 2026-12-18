from periphery.agents.obsidure_readonly_audit import (
    audit_python_workspace,
)


def test_audit_valid_python(tmp_path):
    (tmp_path / "ok.py").write_text("x = 1\n", encoding="utf-8")
    result = audit_python_workspace(tmp_path)
    assert result["status"] == "COMPLETE"
    assert result["files_inspected"] == 1
    assert result["evidence"][0]["path"] == "ok.py"
    assert result["emits_act"] is False


def test_audit_syntax_error(tmp_path):
    (tmp_path / "bad.py").write_text("def broken(:\n", encoding="utf-8")
    result = audit_python_workspace(tmp_path)
    assert result["status"] == "COMPLETE"
    assert result["finding_status"] == "FINDINGS_PRESENT"
    assert result["findings"][0]["kind"] == "PYTHON_PARSE_ERROR"


def test_audit_invalid_root(tmp_path):
    result = audit_python_workspace(tmp_path / "missing")
    assert result["status"] == "BLOCKED"
    assert result["files_inspected"] == 0


def test_audit_no_file_mutation(tmp_path):
    target = tmp_path / "ok.py"
    original = b"x = 1\n"
    target.write_bytes(original)
    before = {p.name for p in tmp_path.iterdir()}
    result = audit_python_workspace(tmp_path)
    after = {p.name for p in tmp_path.iterdir()}
    assert before == after
    assert target.read_bytes() == original
    assert result["memory_write"] is False
