"""E2E tests for UWG V0.98 Consumer Query Facade (CLI & HTTP)."""
from __future__ import annotations

import json
import sqlite3
import threading
import urllib.request
from pathlib import Path

from worldgraph.cli import main as cli_main
from worldgraph.http_api import create_server
from worldgraph.runtime import RuntimeEngine


def _seed_db(db_path: Path) -> None:
    conn = sqlite3.connect(str(db_path))
    try:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE IF NOT EXISTS edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        conn.executemany(
            "INSERT OR REPLACE INTO nodes VALUES (?, ?, ?, ?)",
            [
                ("v096-struct-feedback-regulation", "derived_knowledge", json.dumps({"label": "Feedback Regulation Thermal", "domain": "biology_control"}), "2026-12-18T18:00:00Z"),
                ("v095-derived-oscillator-rlc-isomorphism", "derived_knowledge", json.dumps({"label": "Oscillator RLC Diffusion", "domain": "physics"}), "2026-12-18T18:00:00Z"),
                ("synth-1", "MemoryRepresentation", json.dumps({"label": "thermal synthetic cli record", "synthetic": True}), "2026-12-11 12:55:28"),
            ],
        )
        conn.executemany(
            "INSERT OR REPLACE INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)",
            [
                ("e-1", "v096-struct-feedback-regulation", "FEEDBACK_REGULATION_V096", "v095-derived-oscillator-rlc-isomorphism", "[]", json.dumps({}), "physics"),
            ],
        )
        conn.commit()
    finally:
        conn.close()


def test_v098_cli_patrimony_query(tmp_path: Path, monkeypatch, capsys):
    db_file = tmp_path / "cli_query_v098.sqlite3"
    _seed_db(db_file)
    monkeypatch.setenv("WORLDGRAPH_DB", str(db_file))

    cli_main(["patrimony", "query", json.dumps({"query": "thermal feedback", "limit": 5})])
    out = json.loads(capsys.readouterr().out)
    assert out["status"] == "OK"
    assert any(m["id"] == "v096-struct-feedback-regulation" for m in out["matched_nodes"])
    assert all(m["id"] != "synth-1" for m in out["matched_nodes"])
    assert "model.dynamical_coupling_v094.exec_v094" in out["operators_dispatched"]

    cli_main(["patrimony", "query", json.dumps({"query": "riemann proof"})])
    abst = json.loads(capsys.readouterr().out)
    assert abst["status"] == "justified_abstention"
    assert abst["open_problem_proof_claimed"] is False


def test_v098_http_patrimony_query(tmp_path: Path):
    db_file = tmp_path / "http_query_v098.sqlite3"
    _seed_db(db_file)
    eng = RuntimeEngine(str(db_file))
    srv = create_server(eng, host="127.0.0.1", port=0, enabled=True)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/v1/patrimony/query",
            data=json.dumps({"query": "oscillator rlc diffusion", "limit": 5}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            assert resp.status == 200
            body = json.loads(resp.read().decode("utf-8"))
            assert body["status"] == "OK"
            assert any(m["id"] == "v095-derived-oscillator-rlc-isomorphism" for m in body["matched_nodes"])
            assert "generalization.cross_domain_and_network_v095.exec_v095" in body["operators_dispatched"]
    finally:
        srv.shutdown()
        srv.server_close()
        eng.close()
