"""Build a non-destructive V0.21 working DB from V0.18 consolidation + later knowledge."""
from __future__ import annotations
import hashlib, json, shutil, sqlite3, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "v0.21"
BASE = ROOT / "artifacts" / "v0.18" / "historical_memory_candidate.sqlite3"
SOURCES = [ROOT / "artifacts" / "v0.19" / "usgs_water_cycle_quality_v5.sqlite3",
           ROOT / "artifacts" / "v0.20" / "uwg_v020_candidate_v12.sqlite3"]
TARGET = OUT / "uwg_v021_candidate.sqlite3"
KINDS = {"source", "evidence", "entity", "concept", "assertion", "semantic_proposition", "knowledge_summary",
         "explanatory_model", "method", "knowledge_composition", "knowledge_gap", "contextual_reference_resolution",
         "LearnedLinguisticStructure", "linguistic_frame", "linguistic_analysis", "observation", "scientific_law",
         "mathematical_expression", "procedural_knowledge", "knowledge_transformation", "ContinuumContext",
         "ContinuumTransition", "FractalStructure", "MemoryRepresentation", "PointCloudRecord", "ARSRepresentation",
         "ARDState", "MethodExecutionRecord", "method_execution", "method_experience", "provenance", "symbol",
         "symbol_interpretation", "definition", "knowledge_object", "cognitive_reconstruction_problem"}

def sha(path: Path) -> str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    if TARGET.exists():
        raise SystemExit(f"Refusing to overwrite existing candidate: {TARGET}")
    for path in [BASE, *SOURCES]:
        if not path.exists(): raise SystemExit(f"Required DB missing: {path}")
    shutil.copy2(BASE, TARGET)
    db=sqlite3.connect(TARGET); db.row_factory=sqlite3.Row
    imported=[]; conflicts=[]
    try:
        db.execute("PRAGMA foreign_keys=OFF")
        for source in SOURCES:
            src=sqlite3.connect(source); src.row_factory=sqlite3.Row
            node_counts={}
            for row in src.execute("SELECT id,kind,payload FROM nodes"):
                if row["kind"] not in KINDS: continue
                existing=db.execute("SELECT payload FROM nodes WHERE id=?",(row["id"],)).fetchone()
                if existing:
                    if existing[0] != row["payload"]:
                        conflicts.append({"id":row["id"],"source":str(source.relative_to(ROOT)),"existing_kind":db.execute("SELECT kind FROM nodes WHERE id=?",(row["id"],)).fetchone()[0],"incoming_kind":row["kind"],"merge":"not_performed"})
                    continue
                db.execute("INSERT INTO nodes(id,kind,payload,updated_at) VALUES(?,?,?,CURRENT_TIMESTAMP)",(row["id"],row["kind"],row["payload"]))
                node_counts[row["kind"]]=node_counts.get(row["kind"],0)+1
            edge_count=0
            for row in src.execute("SELECT id,source,predicate,target,dimensions,payload,spatial_frame,temporal_start,temporal_end,semantic_domain,symbolic_system,representation_status FROM edges"):
                if not db.execute("SELECT 1 FROM edges WHERE id=?",(row["id"],)).fetchone():
                    # Preserve a relation only if both endpoints are present in the candidate.
                    if db.execute("SELECT 1 FROM nodes WHERE id=?",(row["source"],)).fetchone() and db.execute("SELECT 1 FROM nodes WHERE id=?",(row["target"],)).fetchone():
                        db.execute("INSERT INTO edges(id,source,predicate,target,dimensions,payload,spatial_frame,temporal_start,temporal_end,semantic_domain,symbolic_system,representation_status) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",tuple(row)); edge_count+=1
            db.commit()
            imported.append({"source":str(source.relative_to(ROOT)),"sha256":sha(source),"nodes_added_by_kind":node_counts,"edges_added":edge_count})
            src.close()
        check=db.execute("PRAGMA integrity_check").fetchone()[0]
        counts={"nodes":db.execute("SELECT COUNT(*) FROM nodes").fetchone()[0],"edges":db.execute("SELECT COUNT(*) FROM edges").fetchone()[0]}
        kinds=dict(db.execute("SELECT kind,COUNT(*) FROM nodes GROUP BY kind").fetchall())
    finally: db.close()
    manifest={"status":"CANDIDATE_BUILT_NON_DESTRUCTIVE","candidate_database":str(TARGET.relative_to(ROOT)),"base":{"path":str(BASE.relative_to(ROOT)),"sha256":sha(BASE),"reported_historical_sources":8,"actual_nodes":22509,"actual_edges":13594},"later_sources":imported,"identity_conflicts_preserved":len(conflicts),"conflict_samples":conflicts[:500],"candidate_counts":counts,"node_kinds":kinds,"integrity_check":check,"source_databases_mutated":False,"historical_base_mutated":False,"identity_merge_performed":False,"policy":"Added only missing records of knowledge-bearing kinds; relation endpoints must exist; conflicts remain separate in this manifest."}
    (OUT/"HISTORICAL_MEMORY_ACTIVATION_V0.21.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    return 0
if __name__=="__main__": raise SystemExit(main())
