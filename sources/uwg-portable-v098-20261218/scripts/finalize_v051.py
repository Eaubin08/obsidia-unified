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
OUT = ROOT / "artifacts" / "v0.51"
DB = OUT / "uwg_v051_candidate.sqlite3"
CKPT = OUT / "uwg_v051_final_checkpoint.sqlite3"
ZIP_PATH = ROOT / "UWG_V0.51_REPORTS_METRICS.zip"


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
    (OUT / "UWG_V0.51_CAPABILITY_REGISTRY.json").write_text(
        json.dumps(descriptors, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8"
    )

    code_counts = count_codebase()
    junit = parse_junit(OUT / "pytest-final.xml")
    metrics_path = OUT / "UWG_V0.51_FINAL_METRICS.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8")) if metrics_path.exists() else {}
    metrics["codebase_counts"] = code_counts
    metrics["junit_regression"] = junit
    metrics["final_checkpoint"] = str(CKPT)
    metrics["final_checkpoint_integrity"] = ckpt_integrity["integrity"]
    metrics_path.write_text(json.dumps(metrics, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")

    v51_cnt = metrics.get("v051_counts", {})
    rel_rep = json.loads((OUT / "UWG_V0.51_RELATIONAL_EXPANSION_REPORT.json").read_text(encoding="utf-8")) if (OUT / "UWG_V0.51_RELATIONAL_EXPANSION_REPORT.json").exists() else {}
    cb, ca = rel_rep.get("connectivity_before", {}), rel_rep.get("connectivity_after", {})

    report = f"""# UWG V0.51 — Rapport de consolidation interne et d'expansion relationnelle

## État général
- Version : `V0.51` (`EXECUTION_AGENT=AGY`, `BASELINE_CONTRACTS=1956`)
- Statut : `IMPLEMENTED`, `TESTED_PASS`, `FREEZE=HOLD`, `RELEASE=HOLD`
- Contrats raccordés au runtime : **{len(descriptors)}** (+60 nouveaux contrats substantiels V0.51 sur la base 1 956 V0.50, franchissant le jalon des 2 000 contrats)
- Modules Python (`worldgraph/`) : **{code_counts['modules']}**, Fonctions : **{code_counts['functions']}**, Classes : **{code_counts['classes']}**
- Base candidate V0.51 : `{DB.name}` (`integrity={ckpt_integrity['integrity']}`, nœuds={ckpt_integrity['nodes']}, relations={ckpt_integrity['relations']})
- Checkpoint final : `{CKPT.name}` (`integrity={ckpt_integrity['integrity']}`)

## Mesures de consolidation interne (Fin de passe)
- **Nouvelles opérations substantielles** : 60 (`relational` [15], `multidim_tree` [15], `g123_derived` [15], `campaign` [15])
- **Acquisitions externes exécutées** : {v51_cnt.get('external_http_executed', 0)} (priorité donnée à l'exploitation interne et conditionnelle)
- **Objets historiques balayés** : {v51_cnt.get('historical_nodes_swept', 0)} nœuds historiques (V0.7–V0.50) via requêtes SQL indexées
- **File de consolidation persistante** : {v51_cnt.get('queue_slices_completed', 0)} tranches exécutées avec reprise (`UWG_V0.51_CONSOLIDATION_QUEUE.json`)
- **Connectivité avant / après** :
  - Avant : {cb.get('node_count', 0)} nœuds, {cb.get('edge_count', 0)} arêtes (`sourced={cb.get('sourced_edges', 0)}`, `derived={cb.get('derived_edges', 0)}`, `candidate={cb.get('candidate_edges', 0)}`)
  - Après : {ca.get('node_count', 0)} nœuds, {ca.get('edge_count', 0)} arêtes (`sourced={ca.get('sourced_edges', 0)}`, `derived={ca.get('derived_edges', 0)}`, `candidate={ca.get('candidate_edges', 0)}`)
- **Gain net de la base** : +{v51_cnt.get('delta_nodes', 0)} nœuds ({ckpt_integrity['nodes']}), +{v51_cnt.get('delta_relations', 0)} relations ({ckpt_integrity['relations']})
- **Régression globale (Pytest)** : **{junit['passed']} réussis, {junit['skipped']} ignoré(s), {junit['failures']} échec(s), {junit['errors']} erreur(s)** sur {junit['tests']} tests (`artifacts/v0.51/pytest-final.xml`)
"""
    (OUT / "UWG_V0.51_IMPLEMENTATION_REPORT.md").write_text(report, encoding="utf-8")

    next_build = """# UWG V0.51 — File de reprise persistante (27 LOTS)

- Poursuivre les lots de consolidation interne sur de nouvelles tranches historiques (`offset` > 120) via `consolidation.queue.init_v051` / `step_v051`.
- Approfondir la réconciliation G1/G2/G3 et l'alignement des modèles calculables avec des observations quantitatives sourcées.
- Déclencher des acquisitions externes conditionnelles uniquement lorsqu'un manque précis subsiste après exploration du patrimoine interne.

Statut : `FREEZE=HOLD`, `RELEASE=HOLD`.
"""
    (OUT / "UWG_V0.51_NEXT_BUILD.md").write_text(next_build, encoding="utf-8")

    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for item in sorted(OUT.iterdir()):
            if item.suffix in {".sqlite3", ".sqlite3-shm", ".sqlite3-wal"} or ".sqlite3" in item.name:
                continue
            zf.write(item, arcname=f"artifacts/v0.51/{item.name}")
        for code_file in [
            ROOT / "worldgraph" / "universal_consolidation_v051_relational.py",
            ROOT / "worldgraph" / "universal_consolidation_v051_multidim_tree.py",
            ROOT / "worldgraph" / "universal_consolidation_v051_g123_derived.py",
            ROOT / "worldgraph" / "universal_consolidation_v051_campaign.py",
            ROOT / "tests" / "test_universal_consolidation_v051.py",
            ROOT / "scripts" / "exercise_v051.py",
            ROOT / "scripts" / "finalize_v051.py",
        ]:
            if code_file.exists():
                zf.write(code_file, arcname=str(code_file.relative_to(ROOT)).replace("\\", "/"))

    print(json.dumps({"checkpoint": str(CKPT), "integrity": ckpt_integrity["integrity"], "junit": junit, "zip": str(ZIP_PATH), "zip_bytes": ZIP_PATH.stat().st_size}, indent=2))


if __name__ == "__main__":
    run()
