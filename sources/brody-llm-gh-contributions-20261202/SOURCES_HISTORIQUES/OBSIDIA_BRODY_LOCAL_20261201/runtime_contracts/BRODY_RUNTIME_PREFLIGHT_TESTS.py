"""Deterministic smoke tests for the local preflight mechanism."""
from __future__ import annotations

import importlib.util
from pathlib import Path
from unittest.mock import patch

_path = Path(__file__).with_name("BRODY_RUNTIME_PREFLIGHT_V1.py")
_spec = importlib.util.spec_from_file_location("brody_runtime_preflight_v1", _path)
_module = importlib.util.module_from_spec(_spec)
assert _spec and _spec.loader
_spec.loader.exec_module(_module)
preflight = _module.preflight

_runner_path = Path(__file__).with_name("BRODY_F10_G14_RUNNER_V1.py")
_runner_spec = importlib.util.spec_from_file_location("brody_f10_g14_runner_v1", _runner_path)
_runner = importlib.util.module_from_spec(_runner_spec)
assert _runner_spec and _runner_spec.loader
_runner_spec.loader.exec_module(_runner)


def run() -> None:
    first = preflight("LINGUISTIC_NATIVE")
    second = preflight("LINGUISTIC_NATIVE")
    assert first["verdict"] == "READY", first
    assert second["verdict"] == "READY", second
    assert first["services_started"] == []
    assert second["services_started"] == []
    cognitive = preflight("COGNITIVE_MEMORY")
    assert cognitive["verdict"] in {"READY", "HOLD"}
    assert all(row["verdict"] != "HOLD_PORT_CONFLICT" for row in first["components"])
    with patch.object(_module, "_port", return_value=True), patch.object(_module, "_processes_for_ports", return_value={"8000": {"pid": 44, "command": "unknown.exe"}}), patch.object(_module, "_http", return_value={"ok": True, "status": 200}):
        conflict = preflight("COGNITIVE_MEMORY")
    assert conflict["components"][1]["verdict"] == "HOLD_PORT_CONFLICT", conflict
    native_run = _runner.run("LINGUISTIC_NATIVE", start_services=False)
    qwen_run = _runner.run("QWEN_ASSISTED", start_services=False)
    assert native_run["verdict"] == "READY", native_run
    assert qwen_run["verdict"] == "READY", qwen_run
    assert native_run["preflight"]["services_started"] == []
    assert qwen_run["preflight"]["services_started"] == []
    print("BRODY_RUNTIME_PREFLIGHT_TESTS_PASS")


if __name__ == "__main__":
    run()
