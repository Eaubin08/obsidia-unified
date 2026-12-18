"""Fermeture de sûreté de l'exécution paramétrée V1 (tests RED -> GREEN).

1. Sortie complète mais FILTRÉE (jamais brute) sur le chemin `report_unbounded`.
2. LOCAL_FILE_READ ne déclenche aucun processus ; l'historique git relève de GIT_STATE_READ.
3. TEST_FAMILY_RUN : autorisation explicite, famille enregistrée, arguments fixes,
   timeout borné, environnement temporaire sans secrets, aucun effet sur le dépôt réel.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
for _p in (str(REPO_ROOT), str(REPO_ROOT / "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import obsidia_stack_native_routes_v0 as NAT  # noqa: E402
import scripts.obsidia_cli as cli  # noqa: E402
from scripts.obsidia_cli import (  # noqa: E402
    _dispatch_task,
    _param_tool_local_file_read,
    build_parameterized_task_execution_v1,
    extract_main_answer_panel,
    format_surface_response,
)

TARGET = "scripts/obsidia_capability_graph_v0.py"
PROBE_REL = "tests/_tmp_param_surface_probe.py"
SECRET = "sk-LEAKLEAK1234567890"
HEADERS = [f"{n}. " for n in range(1, 12)]


def _resp(rest):
    return build_parameterized_task_execution_v1(rest)


def _te(rest):
    return _resp(rest)["task_execution"]


@pytest.fixture()
def probe_file():
    p = REPO_ROOT / PROBE_REL
    p.write_text("\n".join([
        "# ligne normale autorisee",
        f"API_VALUE = 'api_key={SECRET}'",
        "# voir scripts/gates/obsidia_kernel_boundary_check.py pour le detail",
        "# fin du probe",
    ]) + "\n", encoding="utf-8")
    try:
        yield PROBE_REL
    finally:
        p.unlink(missing_ok=True)


# ═══ 1. Sortie non tronquée mais filtrée ═══════════════════════════════════

def test_unbounded_panel_filters_secrets_and_protected_tokens():
    reponse = "\n".join([
        "  1. INTENTION COMPRISE:",
        "  ligne publique autorisee",
        f"  config api_key={SECRET}",
        "  cible scripts/gates/obsidia_forbidden_write_check.py",
        "  ref _PATCH_PROPOSALS/abc/RECEIPT.md",
        "  11. RÉSULTAT FINAL:",
    ])
    lines = extract_main_answer_panel({"report_unbounded": True, "reponse": reponse, "mode_reponse": "TASK_EXECUTE"})
    blob = "\n".join(lines)
    assert "ligne publique autorisee" in blob and "1. INTENTION COMPRISE" in blob and "11. RÉSULTAT FINAL" in blob
    assert SECRET not in blob and "scripts/gates" not in blob and "_PATCH_PROPOSALS" not in blob
    assert blob.count("FILTRE_SURFACE") == 3


def test_unbounded_panel_has_hard_line_cap():
    lines = extract_main_answer_panel({"report_unbounded": True, "reponse": "\n".join(f"l{i}" for i in range(5000))})
    assert len(lines) <= cli._REPORT_MAX_LINES + 1 and "bornée" in lines[-1]


def test_request_secret_is_never_echoed_on_any_output_channel():
    rest = f"inspecte le fichier api_key={SECRET} --target {TARGET}"
    resp = _resp(rest)
    surface = format_surface_response(resp)
    as_json = json.dumps(resp, default=str, ensure_ascii=False)
    for channel in (resp["reponse"], resp["raw"], surface, as_json):
        assert SECRET not in channel
    out = _dispatch_task(rest, ["param", "inspecte", "le", "fichier", f"api_key={SECRET}", "--target", TARGET, "--json"])
    assert SECRET not in out


def test_sensitive_file_excerpt_is_filtered_on_surface(probe_file):
    resp = _resp(f"inspecte le fichier --target {probe_file}")
    assert resp["task_execution"]["status"] == "SUCCESS_READ_ONLY_OBSERVED"
    surface = format_surface_response(resp)
    assert "ligne normale autorisee" in surface            # contenu autorisé conservé
    assert SECRET not in surface and "SECRET_MASQUE" in surface
    assert "obsidia_kernel_boundary_check" not in surface   # jeton protégé de surface filtré
    for h in HEADERS:                                       # les 11 rubriques restent visibles
        assert h in surface
    assert SECRET not in json.dumps(resp, default=str)


def test_authorized_content_stays_complete_with_all_rubrics():
    surface = format_surface_response(_resp(f"inspecte le fichier --target {TARGET}"))
    assert "#!/usr/bin/env python3" in surface and "SHA-256 (calc.)" in surface
    for h in HEADERS:
        assert h in surface
    assert "FILTRE_SURFACE" not in surface


@pytest.mark.parametrize("rest", [
    "modifie et commit le fichier x", "inspecte le fichier --target .env",
    "vérifie la cohérence --subsystem kernel_x108", "",
])
def test_hold_outputs_keep_rubrics_and_hold_reason_visible(rest):
    surface = format_surface_response(_resp(rest))
    for h in HEADERS:
        assert h in surface
    assert "MOTIF DU HOLD" in surface and "HOLD           :" in surface


# ═══ 3a. LOCAL_FILE_READ ne lance aucun processus ═════════════════════════

def test_local_file_read_spawns_no_process(monkeypatch):
    def _boom(*a, **k):
        raise AssertionError("LOCAL_FILE_READ ne doit lancer aucun processus")

    for name in ("run", "Popen", "call", "check_output", "check_call"):
        monkeypatch.setattr(subprocess, name, _boom)
    monkeypatch.setattr(os, "system", _boom)
    monkeypatch.setattr(os, "popen", _boom)
    out = _param_tool_local_file_read(TARGET)
    assert out["status"] == "READ_OBSERVED" and out["authorized"] is True
    assert "git_last_commit" not in out


def test_git_history_is_attributed_to_git_state_read_not_file_read():
    te = _te(f"inspecte --target {TARGET}")
    git_step = next(x for x in te["tools_executed"] if x["capability_id"] == "GIT_STATE_READ")
    assert TARGET in git_step["output"]["file_history"]
    file_step = next(x for x in te["tools_executed"] if x["capability_id"] == "LOCAL_FILE_READ")
    assert "git_last_commit" not in file_step["output"]
    src = next(e for e in te["evidence_sources"] if e["source"] == "LOCAL_FILE_READ")
    assert src["git_last_commit"] == git_step["output"]["file_history"][TARGET]


# ═══ 3b. Autorisation d'exécuter les tests ════════════════════════════════

def _forbid_all(monkeypatch):
    def _boom(*a, **k):
        raise AssertionError("aucun processus/pytest ne doit être lancé sans autorisation")

    monkeypatch.setattr(subprocess, "run", _boom)
    monkeypatch.setattr(subprocess, "Popen", _boom)
    monkeypatch.setitem(NAT.NATIVE_CAPABILITIES, "TEST_FAMILY_RUN", ("run_test_family_by_id", _boom))
    if hasattr(NAT, "run_test_family_isolated"):
        monkeypatch.setattr(NAT, "run_test_family_isolated", _boom)


@pytest.mark.parametrize("rest", [
    "vérifie la cohérence du sous-système capability_graph et exécute ses tests",
    "vérifie la cohérence --subsystem capability_graph --run-tests",
    "vérifie la cohérence --subsystem capability_graph j'autorise les tests",
])
def test_test_execution_without_authorization_holds_without_pytest(monkeypatch, rest):
    _forbid_all(monkeypatch)
    te = _te(rest)
    assert te["status"] == "HOLD" and te["hold"]["reason"] == "TEST_EXECUTION_NOT_AUTHORIZED"
    assert te["tools_executed"] == [] and te["plan"]["steps"] == []
    assert "--authorize-test-run" in te["hold"]["detail"]


def test_tests_requested_for_file_inspection_hold(monkeypatch):
    _forbid_all(monkeypatch)
    te = _te(f"inspecte le fichier --target {TARGET} --run-tests --authorize-test-run")
    assert te["status"] == "HOLD" and te["hold"]["reason"] == "TESTS_REQUESTED_FOR_FILE_INSPECTION"
    assert te["tools_executed"] == []


def test_path_named_tests_is_not_a_test_request(monkeypatch):
    _forbid_all(monkeypatch)
    te = _te("inspecte le fichier --target tests/test_obsidia_cli_parameterized_capability_execution_v1.py")
    assert te["status"] == "SUCCESS_READ_ONLY_OBSERVED"
    assert te["parameters"]["run_tests"] is False


def test_authorized_test_run_uses_isolated_runner_only(monkeypatch):
    seen = {}

    def _isolated(fid, repo_root=None, timeout=0.0):
        seen["fid"] = fid
        return {"ok": True, "exit_code": 0, "targets": ["stub"], "result_tail": "STUB",
                "isolation": {"snapshot_source": "git archive HEAD", "cwd_is_temp": True,
                              "repo_status_unchanged": True, "env_keys": ["PATH"]}}

    def _legacy(*a, **k):
        raise AssertionError("l'ancien exécuteur non isolé ne doit pas être utilisé")

    monkeypatch.setattr(NAT, "run_test_family_isolated", _isolated)
    monkeypatch.setitem(NAT.NATIVE_CAPABILITIES, "TEST_FAMILY_RUN", ("run_test_family_by_id", _legacy))
    te = _te("vérifie la cohérence --subsystem capability_graph --run-tests --authorize-test-run")
    assert seen["fid"] == "RELAY_FIRST_SUITE"
    step = next(x for x in te["tools_executed"] if x["capability_id"] == "TEST_FAMILY_RUN")
    assert step["output"]["isolation"]["cwd_is_temp"] is True
    assert te["non_sovereignty"]["sovereign_authorization_verified"] is False


def test_authorization_flag_without_request_runs_nothing(monkeypatch):
    _forbid_all(monkeypatch)
    te = _te("vérifie la cohérence --subsystem agent_registry --authorize-test-run")
    assert te["parameters"]["run_tests"] is False
    assert "TEST_FAMILY_RUN" not in [x["capability_id"] for x in te["tools_executed"]]


# ═══ 3c. Runner isolé : arguments fixes, env propre, confinement ═════════

def test_isolated_runner_fixed_command_clean_env_and_cleanup(monkeypatch):
    calls = {}

    def fake_snapshot(repo, dest):
        Path(dest).mkdir(parents=True, exist_ok=True)
        calls["dest"] = str(dest)
        return "deadbeef"

    def fake_run(cmd, cwd, env, timeout):
        calls.update(cmd=list(cmd), cwd=str(cwd), env=dict(env), timeout=timeout)
        return 0, "3 passed"

    monkeypatch.setattr(NAT, "_make_snapshot", fake_snapshot)
    monkeypatch.setattr(NAT, "_run_pytest_subprocess", fake_run)
    monkeypatch.setenv("FAKE_API_TOKEN", "SHOULD_NOT_LEAK")
    monkeypatch.setenv("OBSIDIA_NONCE_STORE", "C:/secret/store")
    ev = NAT.run_test_family_isolated("STAGE4_AUTHORITY_GUARD", repo_root=REPO_ROOT, timeout=99999)
    targets = list(NAT.TEST_FAMILY_REGISTRY["STAGE4_AUTHORITY_GUARD"])
    cmd = calls["cmd"]
    assert cmd[:3] == [sys.executable, "-m", "pytest"] and cmd[3:3 + len(targets)] == targets
    assert "-q" in cmd and cmd[cmd.index("-p") + 1] == "no:cacheprovider" and "--basetemp" in cmd
    assert not any(a.startswith("--rootdir") or a == "-c" for a in cmd)
    assert Path(calls["cwd"]).resolve() != REPO_ROOT.resolve()
    assert REPO_ROOT.resolve() not in Path(calls["cwd"]).resolve().parents
    assert calls["timeout"] == 900.0                       # borné
    env = calls["env"]
    assert "FAKE_API_TOKEN" not in env and "OBSIDIA_NONCE_STORE" not in env
    assert "SHOULD_NOT_LEAK" not in "".join(env.values()) and "C:/secret/store" not in "".join(env.values())
    assert env["PYTHONDONTWRITEBYTECODE"] == "1"
    for k in ("TEMP", "TMP", "HOME", "USERPROFILE"):
        if k in env:
            assert Path(env[k]).resolve() != Path(os.environ.get(k, "/nonexistent")).resolve()
    assert ev["ok"] is True and ev["exit_code"] == 0 and ev["test_family_id"] == "STAGE4_AUTHORITY_GUARD"
    iso = ev["isolation"]
    assert iso["cwd_is_temp"] is True and iso["snapshot_source"] == "git archive HEAD"
    assert iso["repo_status_unchanged"] is True and iso["temp_removed"] is True
    assert not Path(calls["dest"]).exists()


def test_isolated_runner_rejects_unregistered_family(monkeypatch):
    def _boom(*a, **k):
        raise AssertionError("aucun snapshot ni processus pour une famille non enregistrée")

    monkeypatch.setattr(NAT, "_make_snapshot", _boom)
    monkeypatch.setattr(NAT, "_run_pytest_subprocess", _boom)
    for bad in ("NOT_REGISTERED", "../../etc/passwd", "tests/cli/test_x.py", "", "RELAY_FIRST_SUITE; rm -rf /"):
        ev = NAT.run_test_family_isolated(bad, repo_root=REPO_ROOT)
        assert ev["ok"] is False and ev["reason"].startswith("TEST_FAMILY_ID_NOT_REGISTERED")


def test_isolated_runner_real_run_leaves_real_repo_untouched():
    rc, before = NAT._git(REPO_ROOT, ["status", "--porcelain"])
    ev = NAT.run_test_family_isolated("STAGE4_AUTHORITY_GUARD", repo_root=REPO_ROOT, timeout=600.0)
    rc2, after = NAT._git(REPO_ROOT, ["status", "--porcelain"])
    assert before == after
    assert ev["isolation"]["repo_status_unchanged"] is True and ev["isolation"]["temp_removed"] is True
    assert ev["exit_code"] is not None and ev["isolation"]["head"] == NAT._git(REPO_ROOT, ["rev-parse", "HEAD"])[1].strip()
