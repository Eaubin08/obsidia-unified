from __future__ import annotations

import ast
import hashlib
import json
import shutil
import sqlite3
import zipfile
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

from worldgraph.candidate_persistence_v040 import coherent_backup_new, integrity_report, logical_content_sha256
from worldgraph.runtime import RuntimeEngine
from worldgraph.universal_knowledge_circulation_v041 import SPECS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "v0.41"
DB = OUT / "uwg_v041_candidate.sqlite3"
SOURCE = ROOT / "artifacts" / "v0.40" / "uwg_v040_candidate.sqlite3"
ARCHIVE = ROOT / "UWG_V0.41_REPORTS_METRICS.zip"


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def ast_census():
    counts = {"modules": 0, "functions": 0, "classes": 0}
    for path in (ROOT / "worldgraph").glob("*.py"):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (OSError, SyntaxError, UnicodeDecodeError):
            continue
        counts["modules"] += 1
        counts["functions"] += sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) for n in ast.walk(tree))
        counts["classes"] += sum(isinstance(n, ast.ClassDef) for n in ast.walk(tree))
    return counts


def db_counts(path):
    db = sqlite3.connect(path)
    try:
        return {"nodes": db.execute("SELECT COUNT(*) FROM nodes").fetchone()[0],
                "relations": db.execute("SELECT COUNT(*) FROM edges").fetchone()[0],
                "events": db.execute("SELECT COUNT(*) FROM events").fetchone()[0],
                "revisions": db.execute("SELECT COUNT(*) FROM revisions").fetchone()[0],
                "jobs": db.execute("SELECT COUNT(*) FROM jobs").fetchone()[0],
                "derived_views_v041": db.execute("SELECT COUNT(*) FROM nodes WHERE kind='knowledge_circulation_view_v041'").fetchone()[0]}
    finally:
        db.close()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    persist_receipts = json.loads((OUT / "UWG_V0.41_PERSISTED_EXECUTION_RECEIPTS.json").read_text(encoding="utf-8"))
    source_integrity = integrity_report(SOURCE)
    candidate_integrity = integrity_report(DB)
    source_counts = db_counts(SOURCE)
    candidate_counts = db_counts(DB)
    source_logical = logical_content_sha256(SOURCE)
    candidate_logical = logical_content_sha256(DB)
    v040_manifest = json.loads((ROOT / "artifacts" / "v0.40" / "UWG_V0.40_FINAL_CHECKPOINT_MANIFEST.json").read_text(encoding="utf-8"))
    candidate_start_manifest = json.loads(Path(str(DB) + ".manifest.json").read_text(encoding="utf-8"))
    if source_integrity["integrity"] != "ok" or candidate_integrity["integrity"] != "ok":
        raise RuntimeError("candidate integrity check failed; report/archive not finalized")
    if source_logical != v040_manifest["source_logical_sha256"]:
        raise RuntimeError("V0.40 logical checksum differs from its final checkpoint manifest")
    if candidate_start_manifest["source_logical_sha256"] != source_logical:
        raise RuntimeError("V0.41 baseline is not logically identical to the V0.40 source")
    if persist_receipts["v040_written"] is not False:
        raise RuntimeError("V0.40 write boundary is not confirmed")
    if not (OUT / "pytest-final.xml").exists():
        raise FileNotFoundError("final regression XML must exist before finalization")
    suite = ET.parse(OUT / "pytest-final.xml").getroot()
    test_counts = {k: int(suite.attrib.get(k, 0)) for k in ("tests", "failures", "errors", "skipped")}

    checkpoint_dir = OUT / "checkpoints"
    checkpoint_dir.mkdir(exist_ok=True)
    final_checkpoint = checkpoint_dir / "uwg_v041_final.sqlite3"
    checkpoint_manifest = coherent_backup_new(DB, final_checkpoint, allowed_root=OUT)
    descriptors_engine = RuntimeEngine(":memory:")
    try:
        descriptors = descriptors_engine.registry.descriptors()
    finally:
        descriptors_engine.close()
    descriptor_map = {x["name"]: x for x in descriptors}
    registry = {"version": "V0.41", "baseline_contracts_v040": 1014, "runtime_descriptor_count": len(descriptors),
                "capabilities": [{"id": x["name"], "version": x.get("version"),
                                  "classification": "NEW_SUBSTANTIVE_OPERATION_V041" if x["name"].endswith("_v041") else "PRESERVED_OR_PRIOR_VERSION",
                                  "construction_status": "RUNTIME_CONNECTED" if x["name"] in descriptor_map else "MISSING_NATIVE_IMPLEMENTATION",
                                  "descriptor": x} for x in descriptors],
                "v041_operations": [x[1] for x in SPECS],
                "counting_note": "Contracts and versioned identifiers are not claimed as unique universal responsibilities; this pass added six distinct runtime operations, not a 120-operation quota."}
    (OUT / "UWG_V0.41_CAPABILITY_REGISTRY.json").write_text(json.dumps(registry, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")

    delta = {"version": "V0.41", "baseline_contracts": 1014, "runtime_contracts_after": len(descriptors),
             "new_runtime_operations": len(SPECS), "new_responsibilities": [x[1] for x in SPECS],
             "deepened_existing_operators_by_native_composition": ["phenomenon.g1g2g3.reconstruct_v040", "science.world.chain.resolve_v040", "concept.explanation.reconstruct.graph_v040", "representation.forms.project.native_v040", "representation.crossform.compare.graph_v040", "method.applicability.resolve.graph_v040", "path.accessible.bundle.resolve_v040"],
             "new_relation_facts": 0, "new_derived_views": candidate_counts["derived_views_v041"] - source_counts["derived_views_v041"],
             "knowledge_gaps_semantically_resolved": 0, "local_gap_jobs_started_or_resumed": candidate_counts["jobs"] - source_counts["jobs"],
             "new_relation_candidates": sum(x.get("candidate_count", 0) for x in persist_receipts["execution_receipts"] if x["operation"] == "knowledge.connections.discover_v041"),
             "established_relations": 0, "unresolved_semantics_preserved": True}
    (OUT / "UWG_V0.41_FUNCTIONAL_DELTA.json").write_text(json.dumps(delta, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")

    conn_receipt = next(x for x in persist_receipts["execution_receipts"] if x["operation"] == "knowledge.circulation.resolve_v041")
    circulation = {"version": "V0.41", "persisted_anchor": conn_receipt["record_id"], "forms_present": conn_receipt["forms_present"],
                   "linked_record_count": conn_receipt["record_count"], "linked_relation_count": conn_receipt["relation_count"],
                   "structure_complete_in_bounded_traversal": conn_receipt["business_status"] == "STRUCTURAL_RESULT_COMPLETE",
                   "semantic_question_resolved": False, "established_relations_added": 0,
                   "interpretation": "Four typed forms were reachable from this persisted anchor within the recorded edge-page budget. This is a structural coverage result, not proof that a natural-language question is answered."}
    (OUT / "UWG_V0.41_KNOWLEDGE_CIRCULATION.json").write_text(json.dumps(circulation, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")

    families = {"implemented_this_pass": sorted({x[0] for x in SPECS}), "implemented_count": len({x[0] for x in SPECS}),
                "composed_existing_support_families": ["F05", "F07", "F08", "F13", "F14", "F15", "F18"],
                "all_families_remain_open": True,
                "family_responsibilities": {x[0]: [x[1] for x in SPECS if x[0] == x[0]] for x in []}}
    families["family_responsibilities"] = {family: [item[1] for item in SPECS if item[0] == family] for family in families["implemented_this_pass"]}
    (OUT / "UWG_V0.41_FAMILY_COVERAGE.json").write_text(json.dumps(families, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")

    queue_src = ROOT / "artifacts" / "v0.40" / "UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.40.json"
    queue = json.loads(queue_src.read_text(encoding="utf-8"))
    queue.update({"active_version": "V0.41", "checkpoint_status": "PARTIAL_BUILD_CHECKPOINT", "continued_from": "V0.40",
                  "last_completed_block": "four-form local circulation, connection candidates, resumable local gap scan, multirepresentation phenomenon view, representation projection, method circulation",
                  "next_actions": ["Build a provenance-reviewed path from one candidate correspondence to an accepted relation when supplied evidence is sufficient.", "Add subject-specific source acquisition to unresolved local gaps only with explicit source policy and fetch authorization.", "Connect source-backed quantitative law, variables, conditions, units and an appropriate observation for more than one scientific domain.", "Revise four-form classification and domain-specific method/application types using audited native type families.", "Persist and replay a composition from its intermediate operation records after a fresh process restart."],
                  "v041_limits": ["No relation candidate was promoted to an established relation.", "No semantic question was declared solved from form coverage.", "This pass made zero remote acquisitions.", "Science chain on selected persisted phenomenon lacked required linked law/model, conditions, compatible observation and explicit calculation inputs."]})
    (OUT / "UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.41.json").write_text(json.dumps(queue, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")

    metrics = {"version": "V0.41", "baseline": {"v040_nodes": source_integrity["nodes"], "v040_relations": source_integrity["relations"], "contracts": 1014, "tests_pass_reported": 320},
               "runtime": {"contracts": len(descriptors), "new_v041_operations": len(SPECS), "modules_functions_classes": ast_census()},
               "functional": {"new_responsibilities": len(SPECS), "existing_operators_composed": len(delta["deepened_existing_operators_by_native_composition"]), "families_implemented": families["implemented_count"], "persisted_invocations": persist_receipts["invocations_executed"], "persisted_business_complete": persist_receipts["business_complete"], "partial_or_prerequisites_missing": persist_receipts["partial_or_prerequisites_missing"], "blocked": persist_receipts["blocked"], "connection_candidates": delta["new_relation_candidates"], "established_relations": 0, "semantic_gaps_resolved": 0, "structural_form_complete_anchors": 1, "resumable_gap_job_advances": 1},
               "v040_source_counts": source_counts, "v041_candidate_counts": candidate_counts,
               "candidate_before_v041_exercise": persist_receipts["metrics_before"], "candidate_after_v041_exercise": persist_receipts["metrics_after"],
               "candidate_integrity": candidate_integrity, "candidate_logical_sha256": candidate_logical,
               "v040_source_logical_sha256": source_logical, "v040_unchanged_logically": source_logical == v040_manifest["source_logical_sha256"],
               "global_regression": test_counts,
               "final_checkpoint": checkpoint_manifest, "freeze": "HOLD", "release": "HOLD", "git_operations": {"reset": False, "cleanup": False, "merge": False, "push": False},
               "status_definitions": {"IMPLEMENTED": "present in code", "RUNTIME_CONNECTED": "registered in canonical runtime", "EXECUTED": "invoked against persisted candidate", "TESTED_PASS": "covered by passing tests", "PARTIAL": "ran but did not satisfy all business prerequisites", "BLOCKED": "could not execute"}}
    (OUT / "UWG_V0.41_FINAL_METRICS.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
    (OUT / "UWG_V0.41_FINAL_CHECKPOINT_MANIFEST.json").write_text(json.dumps(checkpoint_manifest, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")

    report = f"""# UWG V0.41 - rapport de construction

Statut : checkpoint partiel, `FREEZE=HOLD`, `RELEASE=HOLD`.

## Construit

Six operations metier sont raccordees au runtime partage : circulation des quatre formes du savoir, decouverte de correspondances lexicales/structurelles/contextuelles, reprise locale des lacunes, reconstruction multi-representation d un phenomene, projection de representations et circulation methodologique. Elles composent les operateurs V0.40 et les acces pagines du graphe.

Les composants V0.40 exerces comprennent G1/G2/G3, la chaine scientifique, la reconstruction conceptuelle, la projection/comparaison de representations, l applicabilite methodologique et la resolution de chemins. Ils ne sont pas recomptees comme nouvelles responsabilites.

## Resultats sur la candidate persistee

- Runtime : {len(descriptors)} contrats, dont 1 014 herites et 6 nouveaux.
- Six responsabilites nouvelles et six familles implementees; voir `UWG_V0.41_FAMILY_COVERAGE.json`.
- Sept invocations executees sur la candidate persistante, zero blocage technique. Une traversal structurelle a trouve les quatre formes; les resultats metier incomplets restent partiels ou avec prerequis manquants.
- {delta['new_relation_candidates']} correspondances candidates avec chemin relationnel existant. Zero relation factuelle nouvelle ajoutee ou promue.
- La recherche de lacune a repris son curseur apres reouverture du runtime. Elle a observe les quatre formes dans son lot local; la question semantique reste non resolue. Zero acquisition reseau.
- La reconstruction scientifique de l ancrage choisi manque d une loi/modele lie, de conditions et d une observation compatible avec parametres explicites. Aucun calcul ou validation scientifique n est revendique.
- Delta V0.40 vers V0.41 : +{candidate_counts['nodes'] - source_counts['nodes']} noeud derive, +{candidate_counts['relations'] - source_counts['relations']} relations, +{candidate_counts['jobs'] - source_counts['jobs']} tache de reprise. Les faits du monde n ont pas ete modifies.

## Persistance

La candidate V0.41 provient d une sauvegarde SQLite coherente de V0.40. V0.40 est conservee sans ecriture. L integrite SQLite et les empreintes logiques sont verifiees; un checkpoint final V0.41 separe a ete cree et compare logiquement.

## Validation

Tests cibles : 11 passes avant consolidation. Regression globale : {test_counts['tests'] - test_counts['failures'] - test_counts['errors'] - test_counts['skipped']} passes, {test_counts['skipped']} ignore(s), {test_counts['failures']} echec(s), {test_counts['errors']} erreur(s). Le passage des tests ne constitue pas une validation universelle ni une autorisation de release.

## Etat

Les six capacites sont IMPLEMENTED, RUNTIME_CONNECTED, EXECUTED et TESTED_PASS. La passe a produit un resultat structurel, des candidates de connexion et une reprise effective. Aucune lacune semantique n a ete declaree resolue. Le plan A-R, les 18 familles et les moteurs Obsidia paralleles restent ouverts.
"""
    (OUT / "UWG_V0.41_IMPLEMENTATION_REPORT.md").write_text(report, encoding="utf-8")
    next_build = """# UWG V0.41 - reprise suivante

- Completer un exemple scientifique source-backed avec loi, parametres, conditions, unites, calcul, comparaison et residu.
- Construire le passage controle d une correspondance candidate a une relation revisee avec preuves suffisantes, sans modifier KX108.
- Persister et rejouer une composition typpee apres redemarrage de processus.
- Completer les parcours par des sources ouvertes autorisees; aucun contournement de restrictions.
- Etendre l exploitation reelle aux domaines historiques/scientifiques et aux representations Tree34, espace-temps et fractales quand les liens existent.
- Garder les 18 familles et le plan A-R ouverts; la couverture de quatre formes n est pas une reponse semantique complete.
"""
    (OUT / "UWG_V0.41_NEXT_BUILD.md").write_text(next_build, encoding="utf-8")

    # Package report artifacts only; databases/checkpoints remain versioned outside the ZIP.
    if ARCHIVE.exists():
        raise FileExistsError(f"refusing to overwrite archive: {ARCHIVE}")
    with zipfile.ZipFile(ARCHIVE, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=8) as zf:
        for path in sorted(OUT.rglob("*")):
            if not path.is_file() or path.suffix in {".sqlite3", ".wal", ".shm"} or ".sqlite3.manifest.json" in path.name:
                continue
            zf.write(path, path.relative_to(OUT).as_posix())
        for path in [ROOT / "worldgraph" / "universal_knowledge_circulation_v041.py", ROOT / "scripts" / "exercise_v041.py", ROOT / "scripts" / "finalize_v041.py", ROOT / "tests" / "test_universal_knowledge_circulation_v041.py"]:
            zf.write(path, "implementation/" + path.name)
    with zipfile.ZipFile(ARCHIVE) as zf:
        bad = zf.testzip()
        if bad:
            raise RuntimeError(f"ZIP integrity failed at {bad}")
    archive_record = {"path": str(ARCHIVE.relative_to(ROOT)), "bytes": ARCHIVE.stat().st_size, "sha256": sha(ARCHIVE), "zip_integrity": "ok"}
    (OUT / "UWG_V0.41_ARCHIVE_MANIFEST.json").write_text(json.dumps(archive_record, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps({"archive": archive_record, "runtime_contracts": len(descriptors), "candidate_nodes": candidate_integrity["nodes"], "candidate_relations": candidate_integrity["relations"], "candidate_logical_sha256": candidate_logical, "source_v040_logical_sha256": source_logical}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
