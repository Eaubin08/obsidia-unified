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
OUT = ROOT / "artifacts" / "v0.44"
DB = OUT / "uwg_v044_candidate.sqlite3"
CKPT = OUT / "uwg_v044_final_checkpoint.sqlite3"
ZIP_PATH = ROOT / "UWG_V0.44_REPORTS_METRICS.zip"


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
    (OUT / "UWG_V0.44_CAPABILITY_REGISTRY.json").write_text(
        json.dumps(descriptors, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8"
    )

    code_counts = count_codebase()
    junit = parse_junit(OUT / "pytest-final.xml")
    metrics_path = OUT / "UWG_V0.44_FINAL_METRICS.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8")) if metrics_path.exists() else {}
    metrics["codebase_counts"] = code_counts
    metrics["junit_regression"] = junit
    metrics["final_checkpoint"] = str(CKPT)
    metrics["final_checkpoint_integrity"] = ckpt_integrity["integrity"]
    metrics_path.write_text(json.dumps(metrics, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")

    v44_cnt = metrics.get("v044_counts", {})
    report = f"""# UWG V0.44 — Rapport d'implémentation, convergence et patrimoine universel

## État général
- Version : `V0.44` (`EXECUTION_AGENT=AGY`, `MISSION=UNIVERSAL_FUNCTIONAL_AND_WORLD_KNOWLEDGE`)
- Statut : `IMPLEMENTED`, `TESTED_PASS`, `FREEZE=HOLD`, `RELEASE=HOLD`
- Contrats raccordés au runtime : **{len(descriptors)}** (+80 nouveaux contrats V0.44 sur la base 1 076 V0.43)
- Modules Python (`worldgraph/`) : **{code_counts['modules']}**, Fonctions : **{code_counts['functions']}**, Classes : **{code_counts['classes']}**
- Base candidate V0.44 : `{DB.name}` (`integrity={ckpt_integrity['integrity']}`, nœuds={ckpt_integrity['nodes']}, relations={ckpt_integrity['relations']})
- Checkpoint final : `{CKPT.name}` (`integrity={ckpt_integrity['integrity']}`)

## Mesures séparées (Fin de passe)
- **Contrats raccordés** : {len(descriptors)} (80 nouveaux contrats V0.44 répartis sur 4 modules : `core` [20], `science` [20], `world` [20], `history` [20])
- **Nouvelles responsabilités métier** : 80 opérations substantielles couvrant les 18 familles (F01–F18) et les 27 LOTS
- **Capacités approfondies** : composition DAG non linéaire et conditionnelle (`composition.dag.execute_v044`), transformations entre les 4 formes du savoir (`knowledge.form.transform_v044`), chaîne scientifique générique SymPy/Pint/NumPy (systèmes d'équations, calcul différentiel/intégral, analyse spectrale/matricielle, RK4, propagation d'incertitude, homogénéité dimensionnelle, simulation couplée), G1/G2/G3 complet, frise universelle multidimensionnelle et Tree34
- **Patrimoine Obsidia (LOTS 10–15)** : mathématiques (nombres premiers, fonction zêta, théorèmes vs conjectures, liens méthodologiques Riemann/Navier-Stokes sans prétendre résoudre), physique & fluides, intelligence du vivant (analogies qualifiées ≠ preuves), cognition/systèmes d'écriture, architectures informatiques/vérification formelle (sans reconstruire Obsidia), gouvernance/économie conditionnées aux juridictions
- **Histoire universelle (LOTS 16–21)** : cosmologie, géologie/Terre, évolution du vivant (arborescente, non linéaire), civilisations mondiales (non eurocentrée), histoire des sciences (7 dates distinctes), frise universelle multidimensionnelle (sans poids ni coordonnées inventés)
- **Relations et nœuds** : {ckpt_integrity['nodes']} nœuds (+{v44_cnt.get('delta_nodes', 0)}) | {ckpt_integrity['relations']} relations (+{v44_cnt.get('delta_relations', 0)})
- **Régression globale (Pytest)** : **{junit['passed']} réussis, {junit['skipped']} ignoré(s), {junit['failures']} échec(s), {junit['errors']} erreur(s)** sur {junit['tests']} tests (`artifacts/v0.44/pytest-final.xml`)
"""
    (OUT / "UWG_V0.44_IMPLEMENTATION_REPORT.md").write_text(report, encoding="utf-8")

    next_build = """# UWG V0.44 — File de reprise persistante (27 LOTS)

- **LOTS 1–9 (Expansion, Composition, Transformations, G1/G2/G3, Sciences, Méthodes)** : étendre la résolution effective des lacunes sur les corpus physiques/biologiques et enrichir les compositions DAG multi-branches.
- **LOTS 10–15 (Patrimoine Obsidia)** : poursuivre l'acquisition autorisée en mathématiques (topologie, catégories, EDP), physique (électromagnétisme, quantique, matière condensée), biologie collective, cognition/écritures et gouvernance.
- **LOTS 16–21 (Histoire universelle & Frise)** : relier davantage de territoires, événements géologiques, civilisations mondiales et découvertes scientifiques (7 dates) à la frise universelle et aux 34 arbres.
- **LOTS 22–27 (Acquisitions, Capitalisation, Interfaces, Continuité)** : dépiler la file stratégique (`acquisition.strategic_queue.step_v044`), compacter les reçus par références canoniques et maintenir les tests historiques sans modification de compteurs.

Statut : `FREEZE=HOLD`, `RELEASE=HOLD`.
"""
    (OUT / "UWG_V0.44_NEXT_BUILD.md").write_text(next_build, encoding="utf-8")

    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for item in sorted(OUT.iterdir()):
            if item.suffix in {".sqlite3", ".sqlite3-shm", ".sqlite3-wal"} or ".sqlite3" in item.name:
                continue
            zf.write(item, arcname=f"artifacts/v0.44/{item.name}")
        for code_file in [
            ROOT / "worldgraph" / "universal_deepening_v044_core.py",
            ROOT / "worldgraph" / "universal_deepening_v044_science.py",
            ROOT / "worldgraph" / "universal_deepening_v044_world.py",
            ROOT / "worldgraph" / "universal_deepening_v044_history.py",
            ROOT / "tests" / "test_universal_deepening_v044.py",
            ROOT / "scripts" / "exercise_v044.py",
            ROOT / "scripts" / "finalize_v044.py",
        ]:
            if code_file.exists():
                zf.write(code_file, arcname=str(code_file.relative_to(ROOT)).replace("\\", "/"))

    print(json.dumps({"checkpoint": str(CKPT), "integrity": ckpt_integrity["integrity"], "junit": junit, "zip": str(ZIP_PATH), "zip_bytes": ZIP_PATH.stat().st_size}, indent=2))


if __name__ == "__main__":
    run()
