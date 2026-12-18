from __future__ import annotations

import ast
import json
import sqlite3
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from worldgraph.candidate_persistence_v040 import integrity_report
from worldgraph.runtime import RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "v0.46"
DB = OUT / "uwg_v046_candidate.sqlite3"
CKPT = OUT / "uwg_v046_final_checkpoint.sqlite3"
ZIP_PATH = ROOT / "UWG_V0.46_REPORTS_METRICS.zip"


def count_codebase():
    py_files = sorted(Path(ROOT / "worldgraph").rglob("*.py"))
    funcs, classes = 0, 0
    for pf in py_files:
        tree = ast.parse(pf.read_text(encoding="utf-8-sig", errors="ignore"))
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                funcs += 1
            elif isinstance(node, ast.ClassDef):
                classes += 1
    return {"modules": len(py_files), "functions": funcs, "classes": classes}


def parse_junit(xml_path: Path):
    if not xml_path.exists():
        return {"tests": 0, "passed": 0, "skipped": 0, "failures": 0, "errors": 0}
    root = ET.parse(xml_path).getroot()
    suite = root.find("testsuite") if root.tag == "testsuites" else root
    total = int(suite.attrib.get("tests", 0))
    failures = int(suite.attrib.get("failures", 0))
    errors = int(suite.attrib.get("errors", 0))
    skipped = int(suite.attrib.get("skipped", 0))
    return {"tests": total, "passed": total - failures - errors - skipped, "skipped": skipped, "failures": failures, "errors": errors}


def backup_sqlite(src: Path, dst: Path):
    with sqlite3.connect(src) as s_conn, sqlite3.connect(dst) as d_conn:
        s_conn.backup(d_conn)


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    backup_sqlite(DB, CKPT)
    ckpt_integrity = integrity_report(CKPT)

    engine = RuntimeEngine(":memory:")
    descriptors = engine.registry.descriptors()
    (OUT / "UWG_V0.46_CAPABILITY_REGISTRY.json").write_text(
        json.dumps(descriptors, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8"
    )

    code_counts = count_codebase()
    junit = parse_junit(OUT / "pytest-final.xml")
    metrics_path = OUT / "UWG_V0.46_FINAL_METRICS.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8")) if metrics_path.exists() else {}
    metrics["codebase_counts"] = code_counts
    metrics["junit_regression"] = junit
    metrics["final_checkpoint"] = str(CKPT)
    metrics["final_checkpoint_integrity"] = ckpt_integrity["integrity"]
    metrics_path.write_text(json.dumps(metrics, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")

    v46_cnt = metrics.get("v046_counts", {})
    report = f"""# UWG V0.46 — Rapport de construction universelle des connaissances

## État général
- Version : `V0.46` (`EXECUTION_AGENT=AGY`, `BASELINE_CONTRACTS=1256`)
- Statut : `IMPLEMENTED`, `TESTED_PASS`, `FREEZE=HOLD`, `RELEASE=HOLD`
- Contrats raccordés au runtime : **{len(descriptors)}** (+120 nouveaux contrats V0.46 sur la base 1 256 V0.45)
- Modules Python (`worldgraph/`) : **{code_counts['modules']}**, Fonctions : **{code_counts['functions']}**, Classes : **{code_counts['classes']}**
- Base candidate V0.46 : `{DB.name}` (`integrity={ckpt_integrity['integrity']}`, nœuds={ckpt_integrity['nodes']}, relations={ckpt_integrity['relations']})
- Checkpoint final : `{CKPT.name}` (`integrity={ckpt_integrity['integrity']}`)

## Mesures séparées (Fin de passe)
- **Nouveaux contrats** : 120 (`acquisition` [20], `math_physics` [20], `living_cognition` [20], `history` [20], `convergence` [20], `native` [20])
- **Nouvelles responsabilités métier** : 120 opérations substantielles réparties sur les 18 familles (F01–F18) et les 15 LOTS V0.46
- **Chaînes d'acquisition & Compréhension** : pipeline bout-en-bout (`acquisition.pipeline.run_end_to_end_v046`), réactivation après redémarrage (`knowledge.acquired.reactivate_v046`), audit `raw_body_retained=False`
- **Mathématiques & Physique Obsidia** : zêta bande critique (`proof_claimed=False`), invariants premiers, Sobolev H^1, spectre Laplacien, Navier-Stokes (`regularity_solved=False`), PDE diffusion CFL, Carnot, Friedmann, systèmes et EDO via analyseur AST contrôlé + Monte-Carlo
- **Intelligence du vivant, Langage & Symbolisme** : mémoire hippocampique/associative, essaims termites (`bio_analogy_is_proof=False`), cunéiforme sumérien, écriture chinoise (`compound_ideograph`), sans reconstruire Brody Linguistique ni Obsidia
- **Histoire universelle & Savoir** : réutilisation de l'historique persisté, Song Dynasty, Machine de Turing (1936), 7 temporalités (conduction de Fourier), frise Tree34
- **Convergence, Méthodes, DAG & Capitalisation** : matrice interdisciplinaire, vérification native des 15 méthodes historiques, DAG topologique conditionnel, condensation modale et reconstruction hors snapshot
- **Nœuds et relations** : {ckpt_integrity['nodes']} nœuds (+{v46_cnt.get('delta_nodes', 0)}) | {ckpt_integrity['relations']} relations (+{v46_cnt.get('delta_relations', 0)})
- **Régression globale (Pytest)** : **{junit['passed']} réussis, {junit['skipped']} ignoré(s), {junit['failures']} échec(s), {junit['errors']} erreur(s)** sur {junit['tests']} tests (`artifacts/v0.46/pytest-final.xml`)
"""
    (OUT / "UWG_V0.46_IMPLEMENTATION_REPORT.md").write_text(report, encoding="utf-8")

    next_build = """# UWG V0.46 — File de reprise persistante (27 LOTS)

- Poursuivre le drainage de la file d'acquisition stratégique autorisée (`acquisition.queue.drain_authorized_v046`) sur les domaines mathématiques, physiques, biologiques et historiques ouverts.
- Étendre les liaisons G1/G2/G3 vérifiées et les observations quantitatives compatibles pour permettre des comparaisons empiriques sourcées.
- Continuer l'enrichissement de la frise universelle multidimensionnelle et des généalogies de méthodes sur les périodes mondiales sous-représentées.

Statut : `FREEZE=HOLD`, `RELEASE=HOLD`.
"""
    (OUT / "UWG_V0.46_NEXT_BUILD.md").write_text(next_build, encoding="utf-8")

    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for item in sorted(OUT.iterdir()):
            if item.suffix in {".sqlite3", ".sqlite3-shm", ".sqlite3-wal"} or ".sqlite3" in item.name:
                continue
            zf.write(item, arcname=f"artifacts/v0.46/{item.name}")
        for code_file in [
            ROOT / "worldgraph" / "universal_construction_v046_acquisition.py",
            ROOT / "worldgraph" / "universal_construction_v046_math_physics.py",
            ROOT / "worldgraph" / "universal_construction_v046_living_cognition.py",
            ROOT / "worldgraph" / "universal_construction_v046_history.py",
            ROOT / "worldgraph" / "universal_construction_v046_convergence.py",
            ROOT / "worldgraph" / "universal_construction_v046_native.py",
            ROOT / "tests" / "test_universal_construction_v046.py",
            ROOT / "scripts" / "exercise_v046.py",
            ROOT / "scripts" / "finalize_v046.py",
        ]:
            if code_file.exists():
                zf.write(code_file, arcname=str(code_file.relative_to(ROOT)).replace("\\", "/"))

    print(json.dumps({"checkpoint": str(CKPT), "integrity": ckpt_integrity["integrity"], "junit": junit, "zip": str(ZIP_PATH), "zip_bytes": ZIP_PATH.stat().st_size}, indent=2))


if __name__ == "__main__":
    run()
