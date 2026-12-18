"""Bounded local runtime preflight for this repository.

This is an importable Python mechanism, not a new Obsidia CLI. It never stops
processes, installs packages, downloads models, writes memory, or authorizes
actions. Service startup is opt-in and only uses configured launch commands.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = ROOT / "runtime_contracts" / "BRODY_RUNTIME_PROFILES_V1.json"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _http(url: str, timeout: float = 3.0) -> dict[str, Any]:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            body = r.read(512).decode("utf-8", errors="replace")
            return {"ok": True, "status": r.status, "body_preview": body}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}:{exc}"}


def _port(port: int, host: str = "127.0.0.1") -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.4)
        return sock.connect_ex((host, port)) == 0


def _module(name: str) -> dict[str, Any]:
    try:
        spec = importlib.util.find_spec(name)
        return {"present": spec is not None, "origin": getattr(spec, "origin", None)}
    except Exception as exc:
        return {"present": False, "error": f"{type(exc).__name__}:{exc}"}


def _processes_for_ports(ports: list[int]) -> dict[str, Any]:
    if os.name != "nt":
        return {str(p): {"status": "NOT_VERIFIED_PLATFORM"} for p in ports}
    script = "$ports=@(" + ",".join(str(p) for p in ports) + "); $o=@(); foreach($p in $ports){$c=Get-NetTCPConnection -State Listen -LocalPort $p -ErrorAction SilentlyContinue; foreach($x in @($c)){ $w=Get-CimInstance Win32_Process -Filter \"ProcessId=$($x.OwningProcess)\"; $o += [PSCustomObject]@{port=$p;pid=$x.OwningProcess;name=$w.Name;command=$w.CommandLine} }}; $o|ConvertTo-Json -Compress"
    try:
        raw = subprocess.run(["powershell", "-NoProfile", "-Command", script], capture_output=True, text=True, timeout=5, check=False).stdout.strip()
        if not raw:
            return {}
        data = json.loads(raw)
        if isinstance(data, dict):
            data = [data]
        return {str(x["port"]): x for x in data}
    except Exception as exc:
        return {"_error": f"{type(exc).__name__}:{exc}"}


def _wait_health(url: str, timeout: float = 8.0) -> dict[str, Any]:
    deadline = time.monotonic() + timeout
    last: dict[str, Any] = {"ok": False, "error": "NOT_CHECKED"}
    while time.monotonic() < deadline:
        last = _http(url)
        if last.get("ok"):
            return last
        time.sleep(0.25)
    return last


def _start_verified(name: str, spec: dict[str, Any], log_dir: Path) -> dict[str, Any]:
    """Start only the two locally verified service launchers; never stop anything."""
    log_dir.mkdir(parents=True, exist_ok=True)
    port = int(spec.get("ports", [0])[0])
    if name == "memory_api":
        cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ROOT / "scripts/runtime/start_api.ps1"), "-Repo", str(ROOT), "-Port", str(port)]
    elif name == "qwen_llama_server":
        binary = Path(r"C:\Users\Aubin\AppData\Local\Microsoft\WinGet\Packages\ggml.llamacpp_Microsoft.Winget.Source_8wekyb3d8bbwe\llama-server.exe")
        model = Path(spec.get("model_path", ""))
        if not binary.exists() or not model.exists():
            return {"started": False, "verdict": "HOLD_DEPENDENCY_MISSING", "error": "verified_qwen_binary_or_model_missing"}
        cmd = [str(binary), "-m", str(model), "--host", "127.0.0.1", "--port", str(port), "-c", "4096"]
    else:
        return {"started": False, "verdict": "HOLD_LAUNCHER_NOT_VERIFIED", "error": "no_start_recipe"}
    log = (log_dir / f"{name}.log").open("a", encoding="utf-8")
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    proc = subprocess.Popen(cmd, cwd=str(ROOT), stdout=log, stderr=subprocess.STDOUT, creationflags=flags)
    return {"started": True, "pid": proc.pid, "command": cmd, "log": str(log.name)}


def load_config(path: Path = DEFAULT_CONFIG) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def preflight(profile: str, *, config_path: Path = DEFAULT_CONFIG, start_services: bool = False, log_dir: Path | None = None) -> dict[str, Any]:
    cfg = load_config(config_path)
    if profile not in cfg["profiles"]:
        raise ValueError(f"UNKNOWN_PROFILE:{profile}")
    selected = cfg["profiles"][profile]
    names = list(dict.fromkeys(selected["required"] + selected["optional"] + selected["governed"]))
    rows: list[dict[str, Any]] = []
    services_started: list[dict[str, Any]] = []
    all_required_ready = True
    for name in names:
        spec = cfg["components"].get(name)
        if spec is None:
            rows.append({"component": name, "verdict": "HOLD_LAUNCHER_NOT_VERIFIED"})
            if name in selected["required"] or name in selected["governed"]:
                all_required_ready = False
            continue
        modules = {m: _module(m) for m in spec.get("modules", [])}
        module_ok = all(v.get("present") for v in modules.values())
        ports = spec.get("ports", [])
        port_state = {str(p): _port(p) for p in ports}
        process_state = _processes_for_ports(ports)
        started = None
        if start_services and spec.get("launcher") and ports and not any(port_state.values()):
            started = _start_verified(name, spec, log_dir or (ROOT / "_local_audits" / "BRODY_RUNTIME_PREFLIGHT_V1_RUNTIME"))
            if started.get("started"):
                services_started.append({"component": name, "pid": started.get("pid"), "ports": ports, "log": started.get("log")})
                time.sleep(0.5)
                port_state = {str(p): _port(p) for p in ports}
                process_state = _processes_for_ports(ports)
        identity_ok = True
        if spec.get("identity") and any(port_state.values()):
            for p in ports:
                if port_state.get(str(p)):
                    observed = process_state.get(str(p), {})
                    command = observed.get("command") or ""
                    if spec["identity"].lower() not in command.lower():
                        identity_ok = False
        health = _wait_health(spec["health"]) if spec.get("health") and (any(port_state.values()) or (started or {}).get("started")) else (None if not spec.get("health") else {"ok": False, "error": "NOT_RUNNING"})
        if name in selected["governed"]:
            verdict = "HOLD_GOVERNANCE_NOT_VERIFIED"
        elif not identity_ok:
            verdict = "HOLD_PORT_CONFLICT"
        elif not module_ok:
            verdict = "HOLD_DEPENDENCY_MISSING"
        elif spec.get("health") and not (health or {}).get("ok"):
            verdict = "HOLD_HEALTHCHECK_FAILED"
        elif spec.get("type") == "HTTP_SERVER" and spec.get("health") and not any(port_state.values()):
            verdict = "NOT_RUNNING"
        else:
            verdict = "READY"
        rows.append({"component": name, "type": spec["type"], "ports": ports, "port_state": port_state, "process_state": process_state, "health": health, "modules": modules, "launcher": spec.get("launcher"), "started": started, "verdict": verdict})
        if name in selected["required"] or name in selected["governed"]:
            if verdict != "READY":
                all_required_ready = False
    return {"profile": profile, "governance": cfg["governance"], "start_services_requested": start_services, "services_started": services_started, "required_ready": all_required_ready, "components": rows, "verdict": "READY" if all_required_ready else "HOLD"}


def main() -> int:
    parser = argparse.ArgumentParser(description="Repository-local Brody runtime preflight")
    parser.add_argument("--profile", required=True, choices=["LINGUISTIC_NATIVE", "COGNITIVE_MEMORY", "METHOD_SELECTION", "METHOD_SYNTHESIS", "QWEN_ASSISTED", "GOVERNED_PROPOSAL"])
    parser.add_argument("--start-services", action="store_true", help="reserved for verified launchers; never stops or duplicates a service")
    args = parser.parse_args()
    result = preflight(args.profile, start_services=args.start_services)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["verdict"] == "READY" else 2


if __name__ == "__main__":
    raise SystemExit(main())
