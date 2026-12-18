import json
import subprocess
import sys
from pathlib import Path

from periphery.agents import obsidure_readonly_audit as audit


def test_empty_workspace_is_incomplete(tmp_path):
    result = audit.audit_python_workspace(tmp_path)

    assert result["status"] == "INCOMPLETE"
    assert result["files_inspected"] == 0
    assert "NO_PYTHON_FILES" in result["limitations"]


def test_excluded_directory_is_accounted_separately(tmp_path):
    (tmp_path / "valid.py").write_text(
        "value = 42\n", encoding="utf-8"
    )
    cache = tmp_path / "__pycache__"
    cache.mkdir()
    (cache / "ignored.py").write_text(
        "def invalid(:\n", encoding="utf-8"
    )

    result = audit.audit_python_workspace(tmp_path)

    assert result["status"] == "COMPLETE"
    assert result["files_inspected"] == 1
    assert result["files_skipped"] == 0
    assert result["excluded_directories"] == 1


def test_file_limit_fails_closed(tmp_path, monkeypatch):
    for name in ("a.py", "b.py"):
        (tmp_path / name).write_text(
            "value = 1\n", encoding="utf-8"
        )

    monkeypatch.setattr(audit, "MAX_FILES", 1)
    result = audit.audit_python_workspace(tmp_path)

    assert result["status"] == "INCOMPLETE"
    assert result["files_inspected"] == 1
    assert result["files_skipped"] == 1
    assert "FILE_LIMIT_REACHED" in result["limitations"]


def test_cli_audit_outputs_json_without_proposal(tmp_path):
    (tmp_path / "example.py").write_text(
        "value = 42\n", encoding="utf-8"
    )

    repo = Path(__file__).resolve().parents[1]
    command = [
        sys.executable, "-B",
        str(repo / "scripts" / "obsidure_cli.py"),
        "--audit-root", str(tmp_path),
    ]

    result = subprocess.run(
        command,
        cwd=repo,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
    )

    assert result.returncode == 0, result.stderr

    report = json.loads(result.stdout)
    assert report["status"] == "COMPLETE"
    assert report["files_inspected"] == 1
    assert report["readonly"] is True
    assert report["emits_act"] is False
    assert report["decision_authority"] == "KX108_ONLY"


def test_cli_rejects_audit_with_objective(tmp_path):
    repo = Path(__file__).resolve().parents[1]

    result = subprocess.run(
        [
            sys.executable, "-B",
            str(repo / "scripts" / "obsidure_cli.py"),
            "--audit-root", str(tmp_path),
            "--objective", "create patch",
        ],
        cwd=repo,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
    )

    assert result.returncode == 2
    assert "incompatible" in result.stderr.lower()
