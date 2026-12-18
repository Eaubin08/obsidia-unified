"""Minimal F10-G14 runner adapter using BRODY_RUNTIME_PREFLIGHT_V1."""
from __future__ import annotations

import importlib.util
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREFLIGHT_PATH = Path(__file__).with_name("BRODY_RUNTIME_PREFLIGHT_V1.py")
SPEC = importlib.util.spec_from_file_location("brody_runtime_preflight_v1", PREFLIGHT_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def _linguistic_campaign() -> dict:
    from app.semantic.lattice.french_grammar import parse_utterance

    frame = parse_utterance("La porte est ouverte par le garde.", language="fr")
    deps = frame.structural_analysis.get("dependencies", [])
    return {"campaign": "LINGUISTIC_NATIVE", "status": frame.structural_analysis.get("status"), "missing": list(frame.missing), "relations_emitted": [d.get("relation") for d in deps], "provenance": "BRODY_NATIVE_COMPONENT"}


def _qwen_campaign() -> dict:
    from scripts.providers.obsidia_qwen_local_evidence_v0 import run_local_qwen_evidence

    return {"campaign": "QWEN_ASSISTED", "evidence": run_local_qwen_evidence(text="Réponds exactement: F10_G14_QWEN_PREFLIGHT_OK", timeout=30, max_tokens=32), "provenance": "EXISTING_LOCAL_QWEN_RUNTIME"}


def run(profile: str, *, start_services: bool = True, output: Path | None = None) -> dict:
    started = time.perf_counter()
    preflight = MODULE.preflight(profile, start_services=start_services, log_dir=(output.parent / "runtime_logs") if output else None)
    if preflight["verdict"] != "READY":
        result = {"profile": profile, "preflight": preflight, "campaign": None, "verdict": "HOLD_RUNTIME_PREFLIGHT"}
    else:
        campaign = _linguistic_campaign() if profile == "LINGUISTIC_NATIVE" else _qwen_campaign() if profile == "QWEN_ASSISTED" else {"status": "NO_CAMPAIGN_IMPLEMENTED"}
        result = {"profile": profile, "preflight": preflight, "campaign": campaign, "verdict": "READY", "elapsed_s": round(time.perf_counter() - started, 3)}
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    profile = sys.argv[1] if len(sys.argv) > 1 else "LINGUISTIC_NATIVE"
    print(json.dumps(run(profile), ensure_ascii=False, indent=2))
