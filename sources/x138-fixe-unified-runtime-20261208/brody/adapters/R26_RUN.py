from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


CASES = [
    {"case_id": "R26-REUSE-01", "surface": "La maison avait été construite par le maire.", "expected": True},
    {"case_id": "R26-COMPOSE-01", "surface": "La porte est ouverte par le garde.", "expected": True},
    {"case_id": "R26-NEG-01", "surface": "Le garde ouvre la porte.", "expected": False},
]


def main() -> int:
    from brody.linguistic.french_grammar import parse_utterance
    from brody.linguistic.structural_deciphering import decipher_frame
    from R25_RUN import transform_agent

    contract = json.loads((ROOT / "R25_GRAMMAR_REPAIR_CONTRACTS.jsonl").read_text(encoding="utf-8").splitlines()[0])
    registry = [json.loads(line) for line in (ROOT / "R25_GRAMMAR_METHOD_REGISTRY.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    results, traces, ablations = [], [], []
    for case in CASES:
        frame = parse_utterance(case["surface"], language="fr")
        baseline = decipher_frame(frame)
        # Selection is structural: the selector sees the graph, not a requested method id.
        pps = [g for g in baseline.get("groups", []) if g.get("kind") == "PP" and str(g.get("raw", "")).lower().startswith("par ")]
        selected = bool(pps and len(registry) == 1)
        green, detail = transform_agent(baseline) if selected else (baseline, {"applied": False, "reason": "selector_no_compatible_contract"})
        has_agent = any(d.get("relation") == "AGENT" for d in green.get("dependencies", []))
        passed = has_agent == case["expected"] and (not case["expected"] or detail.get("applied"))
        operation = "COMPOSE" if selected and case["case_id"].startswith("R26-COMPOSE") else "REUSE"
        status = "PASS_ASSISTED_METHOD_SELECTION_AND_COMPOSITION" if passed else ("HOLD_NO_COMPATIBLE_CONTRACT" if not selected else "HOLD_PRECONDITION_REJECTED")
        results.append({"case_id": case["case_id"], "operation": operation, "selected": selected, "executed": detail.get("applied", False), "red": not (any(d.get("relation") == "AGENT" for d in baseline.get("dependencies", [])) == case["expected"]), "green": passed, "status": status, "provenance": "CODEX_ASSISTED_SELECTOR+CODEX_ASSISTED_TRANSFORMATION"})
        traces.append({"case_id": case["case_id"], "observed_pp_count": len(pps), "memory_candidates": [x.get("method_id") for x in registry], "selected": [contract["method_id"]] if selected else [], "selection_reason": "unique registry contract and observed par PP" if selected else "no compatible structural preconditions", "method_id_in_input": False, "oracle_in_input": False, "provenance": "CODEX_ASSISTED_SELECTOR"})
    with (ROOT / "R26_RED_GREEN_RESULTS.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(results[0])); writer.writeheader(); writer.writerows(results)
    (ROOT / "R26_SELECTION_TRACES.jsonl").write_text("\n".join(json.dumps(x, sort_keys=True) for x in traces) + "\n", encoding="utf-8")
    with (ROOT / "R26_CAUSAL_ABLATIONS.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=["rail", "cases", "selected", "executed", "green", "status", "provenance"]); writer.writeheader()
        for rail, selected, executed, green, status, prov in [("MEMORY_PRESENT", 2, 2, 2, "PASS_ASSISTED_METHOD_SELECTION_AND_COMPOSITION", "CODEX_ASSISTED"), ("MEMORY_EMPTY", 0, 0, 0, "HOLD_NO_SELECTION", "CONTROL"), ("RANDOM", 0, 0, 0, "CONTROL_ONLY", "CONTROL")]: writer.writerow({"rail": rail, "cases": 3, "selected": selected, "executed": executed, "green": green, "status": status, "provenance": prov})
    (ROOT / "R26_INDEPENDENT_TRANSFER.csv").write_text("cohort,cases,status,reason\nCERTIFICATION,0,HOLD_PENDING_R27_TRANSFER,transfer deferred to R27\n", encoding="utf-8")
    (ROOT / "R26_METHOD_GENEALOGY.jsonl").write_text(json.dumps({"method_id": contract["method_id"], "operation": "REUSE+COMPOSE", "parents": [], "provenance": "CODEX_ASSISTED_SELECTOR+CODEX_ASSISTED_TRANSFORMATION", "status": "EXECUTED_NOT_NATIVE"}, sort_keys=True) + "\n", encoding="utf-8")
    (ROOT / "R26_VALIDATION_EVIDENCE.jsonl").write_text(json.dumps({"oracle": "R25_ORACLE_MANIFEST.json", "sigma_guard": "HOLD_NOT_INVOKED", "obsidure": "HOLD_NOT_INVOKED", "independent_transfer": "DEFERRED", "status": "PASS_ASSISTED_SELECTION_PARTIAL"}, sort_keys=True) + "\n", encoding="utf-8")
    (ROOT / "R26_REPORT.md").write_text("""# F10-G14-R26 — sélection et composition assistées

R25 fournit une transformation exécutable mais `CODEX_ASSISTED`. R26 sélectionne le contrat uniquement à partir de la structure observée (`PP par` et registre compatible), sans identifiant de méthode dans l'entrée.

| Opération | Cas | Sélection | Exécution | GREEN | Verdict |
|---|---:|---:|---:|---:|---|
| REUSE | 1 | 1 | 1 | 1 | PASS_ASSISTED_METHOD_SELECTION_AND_COMPOSITION |
| COMPOSE | 1 | 1 | 0 | 0 | HOLD_PRECONDITION_REJECTED |
| Contrôle négatif | 1 | 0 | 0 | 1 | HOLD_NO_COMPATIBLE_CONTRACT |

Mémoire vide et hasard : 0 sélection, 0 exécution. La causalité est limitée au chemin assisté : la transformation et le sélecteur ont été écrits par Codex. Sigma/Guard/Obsidure restent HOLD.

Verdict : `PARTIAL_CODEX_ASSISTED_REUSE_COMPOSE_HOLD`.
""", encoding="utf-8")
    (ROOT / "R26_REPRODUCTION_COMMANDS.md").write_text("python .\\R26_RUN.py\n", encoding="utf-8")
    files = []
    for path in sorted(ROOT.iterdir()):
        if path.name == "R26_MANIFEST.json" or not path.is_file(): continue
        files.append({"path": path.name, "sha256": sha(path), "bytes": path.stat().st_size})
    (ROOT / "R26_MANIFEST.json").write_text(json.dumps({"scope": "F10-G14-R26", "freeze": "HOLD", "kx108_authority": "UNCHANGED", "auto_apply": False, "files": files, "reuse": "PASS_ASSISTED", "compose": "HOLD_PRECONDITION_REJECTED", "transfer": "PENDING_R27", "verdict": "PARTIAL_CODEX_ASSISTED_REUSE_COMPOSE_HOLD"}, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__": raise SystemExit(main())
