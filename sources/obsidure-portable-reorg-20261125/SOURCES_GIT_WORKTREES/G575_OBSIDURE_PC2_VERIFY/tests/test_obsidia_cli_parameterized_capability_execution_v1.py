"""Tests de l'exécution paramétrée par capacités réelles (`task param`).

Vérifie : sélection dynamique selon demande/cible, exécution READ_ONLY uniquement,
HOLD sur cible interdite/inconnue/ambiguë/capacité absente, aucune mesure favorable
inventée, autorité souveraine absente, et non-régression des anciens parcours.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
for _p in (str(REPO_ROOT), str(REPO_ROOT / "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import obsidia_capability_graph_v0 as G  # noqa: E402
import obsidia_stack_native_routes_v0 as NAT  # noqa: E402
from scripts.obsidia_cli import (  # noqa: E402
    _dispatch_task,
    answer_router,
    build_parameterized_task_execution_v1,
    build_terminal_task_execution_v1,
    format_surface_response,
    load_registry,
)

TARGET = "scripts/obsidia_capability_graph_v0.py"


@pytest.fixture(scope="module")
def registry():
    from scripts.obsidia_cli import REGISTRY_PATH
    return load_registry(REGISTRY_PATH)


def _te(rest, registry=None):
    return build_parameterized_task_execution_v1(rest, registry=registry)["task_execution"]


def _tool_ids(te):
    return [x["capability_id"] for x in te["tools_executed"]]


# ── Scénario 1 : inspection paramétrée d'une cible autorisée ───────────────

def test_inspect_authorized_target_reports_real_observations():
    te = _te(f'inspecte le fichier --target {TARGET}')
    assert te["intent"]["resolved_intent"] == "INSPECT_FILE"
    assert te["status"] == "SUCCESS_READ_ONLY_OBSERVED" and te["hold"] is None
    assert te["target"]["authorized"] is True and te["target"]["inspected"] is True
    assert _tool_ids(te) == ["LOCAL_FILE_READ", "GIT_STATE_READ"]
    real = (REPO_ROOT / TARGET).read_bytes()
    assert te["data_read"]["sha256_computed_now"] == hashlib.sha256(real).hexdigest()
    assert te["data_read"]["line_count"] == len(real.decode("utf-8", "replace").splitlines())
    assert te["data_read"]["structure"]["parse"] == "PYTHON_SYNTAX_OK"
    # fraîcheur explicite, sources identifiées
    src = {e["source"]: e for e in te["evidence_sources"]}
    assert src["LOCAL_FILE_READ"]["freshness"] == "LIVE_READ_THIS_SESSION"
    assert "file_age_days" in src["LOCAL_FILE_READ"] and src["GIT_STATE_READ"]["ok"] is True


def test_inspection_is_read_only_and_agents_not_faked():
    before = (REPO_ROOT / TARGET).stat().st_mtime_ns
    te = _te(f"inspecte --target {TARGET}")
    assert (REPO_ROOT / TARGET).stat().st_mtime_ns == before
    assert te["personal_agents_executed"] == [] and te["evaluators_executed"] == []
    ns = te["non_sovereignty"]
    assert ns["sovereign_authorization_verified"] is False
    assert ns["sovereign_act_emitted"] is False and ns["decision_authority"] == "KX108_ONLY"
    blob = json.dumps(te, default=str)
    for fake in ('"GRANTED"', '"PASS"', "abc123", "def456"):
        assert fake not in blob


def test_target_extracted_from_request_text():
    te = _te(f"inspecte le fichier {TARGET}")
    assert te["parameters"]["target_source"] == "EXTRAIT_DU_TEXTE"
    assert te["target"]["inspected"] is True


# ── Contrôles négatifs : cible interdite / inconnue ────────────────────────

@pytest.mark.parametrize("target,verdict", [
    (".env", "DENIED_SECRET"),
    ("../../Windows/win.ini", "DENIED_OUT_OF_REPO"),
    ("README.md", "DENIED_OUT_OF_ROOT"),
    ("scripts/inexistant_xyz.py", "NOT_FOUND"),
    ("proofs/lean/lake-manifest.json.pdf", "DENIED_FORMAT"),
])
def test_forbidden_or_unknown_target_holds_without_reading(target, verdict):
    te = _te(f"inspecte le fichier --target {target}")
    assert te["status"] == "HOLD" and te["hold"]["reason"] == f"TARGET_{verdict}"
    assert te["target"]["authorized"] is False and te["target"]["inspected"] is False
    assert te["data_read"] == {}
    assert _tool_ids(te) == ["LOCAL_FILE_READ"]          # arrêt immédiat, rien d'autre
    assert te["tools_executed"][0]["status"] == "DENIED_BY_POLICY"
    assert "excerpt_lines" not in json.dumps(te)


@pytest.mark.parametrize("request_text", [
    "modifie le fichier scripts/obsidia_cli.py",
    "inspecte puis commit scripts/obsidia_cli.py",
    "lis le fichier et push",
    "inspecte https://example.org/x.py",
    "exécute bash sur le fichier",
])
def test_mutation_shell_external_requests_hold_with_no_tool(request_text):
    te = _te(request_text)
    assert te["status"] == "HOLD" and te["hold"]["reason"] == "REQUEST_OUT_OF_PERMISSION"
    assert te["tools_executed"] == [] and te["plan"]["steps"] == []
    assert te["gate_plan"]["status"] == "HOLD_POLICY_DENIED"


@pytest.mark.parametrize("rest,reason", [
    ("", "EMPTY_REQUEST"),
    ("fais quelque chose", "INTENT_UNKNOWN"),
    ("inspecte le fichier", "MISSING_TARGET"),
    ("vérifie la cohérence", "MISSING_SUBSYSTEM"),
    (f"inspecte et vérifie la cohérence --target {TARGET}", "AMBIGUOUS_INTENT"),
    (f"inspecte --target {TARGET} --subsystem capability_graph", "AMBIGUOUS_PARAMETERS"),
    ("vérifie la cohérence --subsystem kernel_x108", "UNKNOWN_SUBSYSTEM"),
    (f"vérifie la cohérence --target {TARGET}", "PARAMETER_INTENT_MISMATCH"),
])
def test_incomplete_or_ambiguous_requests_hold(rest, reason):
    te = _te(rest)
    assert te["status"] == "HOLD" and te["hold"]["reason"] == reason
    assert te["tools_executed"] == []
    assert te["gate_plan"]["status"].startswith("HOLD")


def test_absent_capability_triggers_hold(monkeypatch):
    monkeypatch.delitem(G._GRAPH, "LOCAL_FILE_READ")
    te = _te(f"inspecte --target {TARGET}")
    assert te["status"] == "HOLD" and te["hold"]["reason"] == "CAPABILITY_ABSENT_OR_NOT_AUTHORIZED"
    assert te["tools_executed"] == []


def test_unavailable_capability_triggers_hold(monkeypatch):
    patched = dict(G._GRAPH["LOCAL_FILE_READ"], availability="PARTIAL_NOT_WIRED")
    monkeypatch.setitem(G._GRAPH, "LOCAL_FILE_READ", patched)
    te = _te(f"inspecte --target {TARGET}")
    assert te["status"] == "HOLD" and te["tools_executed"] == []


# ── Scénario 2 : sélection dynamique multi-organes ────────────────────────

def test_consistency_selection_depends_on_request(monkeypatch):
    calls = []

    def _stub_runner(fid, repo_root=None, timeout=0.0):  # remplace UNIQUEMENT l'exécuteur pytest
        calls.append(fid)
        return {"ok": True, "exit_code": 0, "targets": ["stub"], "result_tail": "STUB"}

    monkeypatch.setattr(NAT, "run_test_family_isolated", _stub_runner)
    monkeypatch.setitem(NAT.NATIVE_CAPABILITIES, "TEST_FAMILY_RUN", ("run_test_family_by_id", _stub_runner))
    without = _te("vérifie la cohérence du sous-système capability_graph")
    with_tests = _te("vérifie la cohérence du sous-système capability_graph et exécute ses tests --authorize-test-run")
    assert "TEST_FAMILY_RUN" not in [s["capability_id"] for s in without["plan"]["steps"]]
    assert any(c["capability_id"] == "TEST_FAMILY_RUN" for c in without["capabilities"]["not_selected"])
    assert [s["capability_id"] for s in with_tests["plan"]["steps"]].count("TEST_FAMILY_RUN") == 1
    assert calls == ["RELAY_FIRST_SUITE"]
    # sous-système différent => fichiers et organes différents
    other = _te("vérifie la cohérence --subsystem agent_registry")
    files_a = set(without["data_read"]["files"])
    files_b = set(other["data_read"]["files"])
    assert files_a == {"scripts/obsidia_capability_graph_v0.py", "scripts/obsidia_stack_native_routes_v0.py"}
    assert files_b == {"periphery/agent_registry.py"} and files_a.isdisjoint(files_b)


def test_failed_tests_are_propagated_not_hidden(monkeypatch):
    def _failing(fid, repo_root=None, timeout=0.0):
        return {"ok": False, "exit_code": 1, "targets": ["stub"], "result_tail": "1 failed"}

    monkeypatch.setattr(NAT, "run_test_family_isolated", _failing)
    monkeypatch.setitem(NAT.NATIVE_CAPABILITIES, "TEST_FAMILY_RUN", ("run_test_family_by_id", _failing))
    te = _te("vérifie la cohérence --subsystem capability_graph --run-tests --authorize-test-run")
    assert te["result"] == "INCONSISTENCIES_OBSERVED"
    assert any("test_family:RELAY_FIRST_SUITE" in a for a in te["anomalies"])


def test_tests_requested_without_family_is_reported_not_faked():
    te = _te("vérifie la cohérence --subsystem agent_registry --run-tests --authorize-test-run")
    assert te["capabilities"]["missing_or_unavailable"][0]["reason"].startswith("AUCUNE_FAMILLE_ENREGISTREE_POUR")
    assert te["result"] == "CONSISTENCY_INCOMPLETE_CAPABILITY_MISSING"
    assert te["status"] == "COMPLETED_PARTIAL"
    assert "TEST_FAMILY_RUN" not in _tool_ids(te)


def test_consistency_findings_match_independent_recomputation():
    """Le résultat dépend des données réelles : l'anomalie du catalogue est recalculée ici."""
    import scripts.obsidia_cli as cli
    declared = {e["capability"] for e in cli._TASK_CAPABILITIES_CATALOG.values()}
    expected_missing = sorted(declared - set(G.capability_ids()))
    te = _te("vérifie la cohérence --subsystem capability_graph")
    ctl = {c["control"]: c for c in te["controls"]}
    c = ctl["cli_task_catalog_capabilities_declared_in_graph"]
    assert (c["result"] == "OBSERVED_ANOMALY") == bool(expected_missing)
    for cap in expected_missing:
        assert cap in c["detail"]
    assert (te["result"] == "INCONSISTENCIES_OBSERVED") == bool(te["anomalies"])


def test_agent_registry_probe_reads_real_registry():
    from periphery import agent_registry as AR
    te = _te("vérifie la cohérence --subsystem agent_registry")
    ctl = {c["control"]: c for c in te["controls"]}
    assert f"{len(AR.list_agents())} agents enregistrés" in ctl["registry_ids_unique"]["detail"]
    assert set(_tool_ids(te)) == {"GIT_STATE_READ", "LOCAL_FILE_READ", "ORGAN_PROBE"}


# ── Graphe, CLI, receipts, non-régression ──────────────────────────────────

def test_local_file_read_capability_is_read_only_and_grants_nothing():
    cap = G.get_capability("LOCAL_FILE_READ")
    assert cap["read_write"] == "READ" and cap["grants_authority"] is False
    assert cap["is_execution_authority"] is False and cap["availability"] == "AVAILABLE"
    assert G.resolve_capability_for_kind("LOCAL_FILE_READ")["capability_id"] == "LOCAL_FILE_READ"


def test_cli_json_and_text_entry(registry):
    out = _dispatch_task(f"param inspecte --target {TARGET} --json",
                         ["param", "inspecte", "--target", TARGET, "--json"], registry=None)
    data = json.loads(out)
    assert data["task_execution"]["task"] == "param" and data["mode_reponse"] == "TASK_EXECUTE"
    txt = _dispatch_task("param inspecte", ["param", "inspecte", "--target", TARGET], registry=None)
    for n in range(1, 12):
        assert f"{n}. " in txt
    assert "11. RÉSULTAT FINAL" in txt


def test_answer_router_path_shows_full_report(registry):
    resp = answer_router(f"task param inspecte --target {TARGET}", registry)
    assert resp["task_execution"]["task"] == "param"
    txt = format_surface_response(resp)
    assert "10. AUTORISATION SOUVERAINE" in txt and "11. RÉSULTAT FINAL" in txt


def test_receipt_has_no_file_content_and_carries_hold_reason(registry, tmp_path):
    rel = f".local_obsidia/receipts/test_param_{tmp_path.name}.jsonl"
    reg = dict(registry)
    reg["receipt_path"] = rel
    target_file = REPO_ROOT / rel
    try:
        _dispatch_task("param inspecte", ["param", "inspecte", "--target", TARGET], registry=reg)
        _dispatch_task("param inspecte", ["param", "inspecte", "--target", ".env"], registry=reg)
        lines = [json.loads(x) for x in target_file.read_text(encoding="utf-8").strip().splitlines()]
        ok, held = lines[-2], lines[-1]
        assert ok["task"] == "param" and ok["resolved_intent"] == "INSPECT_FILE" and ok["target_rel"] == TARGET
        assert held["hold_reason"] == "TARGET_DENIED_SECRET" and held["target_rel"] is None
        for r in (ok, held):
            assert r["sovereign"] is False and r["sovereign_authorization_verified"] is False
            assert r["cryptographic_sovereign_seal"] is False and r["decision_authority"] == "KX108_ONLY"
        assert "excerpt" not in target_file.read_text(encoding="utf-8")
    finally:
        if target_file.exists():
            target_file.unlink()


def test_legacy_fixed_tasks_and_operator_cards_preserved():
    r1 = build_terminal_task_execution_v1("repo_audit")
    assert r1["task_execution"]["task"] == "repo_audit"
    r2 = build_terminal_task_execution_v1("coordinated_validation")
    assert r2["task_execution"]["task"] == "coordinated_validation"
    card = _dispatch_task("prépare un patch pour corriger le bug", None)
    assert "OBSIDIA OPERATOR TASK CARD" in card
    cat = build_terminal_task_execution_v1("list")
    assert cat["task_execution"]["available_tasks"] == ["repo_audit", "coordinated_validation"]
    assert "task param" in cat["reponse"]
