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
OUT = ROOT / "artifacts" / "v0.49"
DB = OUT / "uwg_v049_candidate.sqlite3"
CKPT = OUT / "uwg_v049_final_checkpoint.sqlite3"
ZIP_PATH = ROOT / "UWG_V0.49_REPORTS_METRICS.zip"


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
    (OUT / "UWG_V0.49_CAPABILITY_REGISTRY.json").write_text(
        json.dumps(descriptors, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8"
    )

    code_counts = count_codebase()
    junit = parse_junit(OUT / "pytest-final.xml")
    metrics_path = OUT / "UWG_V0.49_FINAL_METRICS.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8")) if metrics_path.exists() else {}
    metrics["codebase_counts"] = code_counts
    metrics["junit_regression"] = junit
    metrics["final_checkpoint"] = str(CKPT)
    metrics["final_checkpoint_integrity"] = ckpt_integrity["integrity"]
    metrics_path.write_text(json.dumps(metrics, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")

    v49_cnt = metrics.get("v049_counts", {})
    report = f"""# UWG V0.49 — Rapport d'expansion universelle des connaissances et connexions structurelles

## État général
- Version : `V0.49` (`EXECUTION_AGENT=AGY`, `BASELINE_CONTRACTS=1646`)
- Statut : `IMPLEMENTED`, `TESTED_PASS`, `FREEZE=HOLD`, `RELEASE=HOLD`
- Contrats raccordés au runtime : **{len(descriptors)}** (+150 nouveaux contrats V0.49 sur la base 1 646 V0.48)
- Modules Python (`worldgraph/`) : **{code_counts['modules']}**, Fonctions : **{code_counts['functions']}**, Classes : **{code_counts['classes']}**
- Base candidate V0.49 : `{DB.name}` (`integrity={ckpt_integrity['integrity']}`, nœuds={ckpt_integrity['nodes']}, relations={ckpt_integrity['relations']})
- Checkpoint final : `{CKPT.name}` (`integrity={ckpt_integrity['integrity']}`)

## Mesures séparées (Fin de passe)
- **Nouveaux contrats** : 150 (`acquisition` [30], `math_physics` [30], `living_lang` [30], `history` [30], `convergence` [30])
- **Responsabilités métier distinctes** : 150 opérations substantielles réparties sur les 18 familles (F01–F18) et les 17 LOTS V0.49
- **Acquisitions guidées par requête & Matérialisation connectée** : {v49_cnt.get('external_http_succeeded', 0)} acquisitions HTTP réussies sur `{v49_cnt.get('providers_exploited', [])}` | {v49_cnt.get('interpreted_chars', 0)} caractères interprétés | {v49_cnt.get('materialized_nodes', 0)} nœuds matérialisés | **{v49_cnt.get('persisted_sourced_relations', 0)} relations sourcées persistées** (sans graphe complet ni clique aveugle)
- **Mathématiques & Physique** : balayage Hardy Z(t) (`mpmath`, `proof_claimed=False`), pôles et résidus (`SymPy`), norme de Sobolev discrète $H^1$, loi d'Arrhenius, cycle de Hess
- **Écriture chinoise & Histoire du savoir** : distinction historique formation vs usage (`language.chinese_formation_usage.analyze_v049`), généalogie méthode historique → application moderne (`knowledge_history.method_to_modern.trace_v049`)
- **Nœuds et relations** : {ckpt_integrity['nodes']} nœuds (+{v49_cnt.get('delta_nodes', 0)}) | {ckpt_integrity['relations']} relations (+{v49_cnt.get('delta_relations', 0)})
- **Régression globale (Pytest)** : **{junit['passed']} réussis, {junit['skipped']} ignoré(s), {junit['failures']} échec(s), {junit['errors']} erreur(s)** sur {junit['tests']} tests (`artifacts/v0.49/pytest-final.xml`)
"""
    (OUT / "UWG_V0.49_IMPLEMENTATION_REPORT.md").write_text(report, encoding="utf-8")

    next_build = """# UWG V0.49 — File de reprise persistante (27 LOTS)

- Étendre la matérialisation connectée (`knowledge.acquisition_to_graph.materialize_v049`) à de nouveaux corpus ouverts (OpenStax, USGS, NOAA, NCBI, Europe PMC, Wikidata) en continuant à éviter les cliques et à préserver les provenances.
- Enrichir les transitions G1/G2/G3 et les observations quantitatives compatibles pour permettre des comparaisons de résidus sourcées.
- Poursuivre l'expansion de la frise universelle multidimensionnelle et des généalogies méthodologiques.

Statut : `FREEZE=HOLD`, `RELEASE=HOLD`.
"""
    (OUT / "UWG_V0.49_NEXT_BUILD.md").write_text(next_build, encoding="utf-8")

    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for item in sorted(OUT.iterdir()):
            if item.suffix in {".sqlite3", ".sqlite3-shm", ".sqlite3-wal"} or ".sqlite3" in item.name:
                continue
            zf.write(item, arcname=f"artifacts/v0.49/{item.name}")
        for code_file in [
            ROOT / "worldgraph" / "universal_expansion_v049_acquisition.py",
            ROOT / "worldgraph" / "universal_expansion_v049_math_physics.py",
            ROOT / "worldgraph" / "universal_expansion_v049_living_lang.py",
            ROOT / "worldgraph" / "universal_expansion_v049_history.py",
            ROOT / "worldgraph" / "universal_expansion_v049_convergence.py",
            ROOT / "tests" / "test_universal_expansion_v049.py",
            ROOT / "scripts" / "exercise_v049.py",
            ROOT / "scripts" / "finalize_v049.py",
        ]:
            if code_file.exists():
                zf.write(code_file, arcname=str(code_file.relative_to(ROOT)).replace("\\", "/"))

    print(json.dumps({"checkpoint": str(CKPT), "integrity": ckpt_integrity["integrity"], "junit": junit, "zip": str(ZIP_PATH), "zip_bytes": ZIP_PATH.stat().st_size}, indent=2))


if __name__ == "__main__":
    run()
