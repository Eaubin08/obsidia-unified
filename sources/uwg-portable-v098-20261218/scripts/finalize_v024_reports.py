"""Finalize V0.24 outcome notes and rebuild the reports-only archive."""
from __future__ import annotations

import hashlib
import json
import sqlite3
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "v0.24"
DB = OUT / "uwg_v024_candidate.sqlite3"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    integrity = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True).execute("pragma integrity_check").fetchone()[0]
    acq = json.loads((OUT / "ACQUISITION_CAMPAIGN_RESULTS_V0.24.json").read_text(encoding="utf-8"))
    corpus = json.loads((OUT / "REAL_SCIENTIFIC_CORPUS_STATISTICS_V0.24.json").read_text(encoding="utf-8"))
    models = json.loads((OUT / "EXPLANATORY_MODELS_V0.24.json").read_text(encoding="utf-8"))
    concepts = json.loads((OUT / "NEW_KNOWLEDGE_OBJECTS_V0.24.json").read_text(encoding="utf-8"))
    prop_count = json.loads((OUT / "SCIENTIFIC_PROPOSITION_EXAMPLES_V0.24.json").read_text(encoding="utf-8"))
    summaries = json.loads((OUT / "NATIVE_SUMMARY_EXAMPLES_V0.24.json").read_text(encoding="utf-8"))
    summary = summaries.get("summaries", [])
    nodes = json.loads((OUT / "INTELLECTUAL_PATRIMONY_REGISTRY_V0.24.json").read_text(encoding="utf-8"))
    graph_nodes = sum(nodes["node_counts"].values())
    graph_edges = sum(nodes["edge_counts"].values())

    (OUT / "UWG_GLOBAL_DASHBOARD_V0.24.md").write_text(
        "# UWG V0.24 dashboard\n\n"
        f"- Candidate database integrity: **{integrity}**\n"
        f"- Candidate graph: **{graph_nodes:,} nodes / {graph_edges:,} edges**\n"
        f"- Candidate database: **{DB.stat().st_size:,} bytes**; V0.23 snapshot baseline: **753,684,480 bytes**\n"
        f"- New source records: **{corpus['new_acquired_sources']}**, across **{len(corpus['domains'])} domains**\n"
        f"- Campaign states: **{acq['status_counts']}**; reported processed characters: **{acq['characters_reported_by_comprehension_coverage']:,}**\n"
        f"- Linked semantic proposition candidates: **{len(prop_count.get('semantic_propositions', []))}**; concept records: **{len(concepts.get('concepts', []))}**; summaries: **{len(summary)}**\n"
        f"- Candidate explanatory models built from campaign material: **{len(models.get('new_models_from_campaign', []))}**; scientific validity not independently reviewed\n"
        "- Full corpus-quality assessment: **QUALITY_NOT_EVALUATED**; long-form book synthesis, gap-triggered acquisition, new native fractal/multidimensional/ARS/ARD construction, and post-restart reuse remain unexercised.\n"
        "- Release: **HOLD**\n\n"
        "Extraction candidates and operational records are not verified scientific knowledge.\n",
        encoding="utf-8",
    )
    (OUT / "FINAL_TEST_RESULTS_V0.24.md").write_text(
        "# V0.24 final test results\n\n"
        "- `py_compile` on changed runtime, API, CLI, HTTP, campaign, report, and test files: **PASS**.\n"
        "- Full pytest suite: **175 passed, 1 skipped, 0 failed** (81.29 s).\n"
        f"- Candidate SQLite `PRAGMA integrity_check`: **{integrity}**.\n"
        "- Initial regression: research reuse path omitted by the cognitive-kind filter; added `path` to the permitted kinds. Targeted regression and final full suite passed.\n"
        "- Corpus scientific quality: **QUALITY_NOT_EVALUATED**.\n- Release: **HOLD**.\n",
        encoding="utf-8",
    )
    (OUT / "V0.24_LIMITATIONS.md").write_text(
        "# V0.24 limitations\n\n"
        "- Direct runtime HTTPS acquisition could not use this environment's proxy-only network route. Pages were staged through OS transport after allowlist and redirect-host checks, then ingested through the canonical UWG runtime's authorized local-file source path.\n"
        "- Nine source pages across six knowledge domains were registered; two jobs remain partial, including a NumPy contract error. The ingestion is a first campaign, not the requested broad scientific library.\n"
        "- Some NASA page extraction includes neighboring/navigation material. Source-linked records remain candidates.\n"
        "- Three source-derived candidate explanatory models and one deterministically checked symbolic integration were exercised; no independent scientific review was performed. The failed `cos(x)` symbolic input remains documented.\n"
        "- No multi-chapter book synthesis, gap-triggered acquisition, post-restart reuse, new native fractal/multidimensional/ARS/ARD construction, or broad summary fidelity evaluation is claimed.\n"
        "- Raw staged source pages and the candidate database are excluded from the reports archive.\n- RELEASE=HOLD.\n",
        encoding="utf-8",
    )
    report_files = [
        p for p in OUT.iterdir()
        if p.is_file() and (p.name.endswith("_V0.24.json") or p.name.endswith("_V0.24.csv"))
        and p.name != "MEMORY_BASE_V0.24.json"
    ]
    report_files += [OUT / name for name in ("IMPLEMENTATION_REPORT_V0.24.md", "UWG_GLOBAL_DASHBOARD_V0.24.md", "FINAL_TEST_RESULTS_V0.24.md", "V0.24_LIMITATIONS.md")]
    archive = OUT / "UWG_V0.24_REPORTS_METRICS.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for path in sorted(set(report_files)):
            if path.exists():
                zf.write(path, arcname=path.name)
    with zipfile.ZipFile(archive) as zf:
        bad = zf.testzip()
        count = len(zf.namelist())
    print(json.dumps({"archive": str(archive), "bytes": archive.stat().st_size, "sha256": sha256(archive), "files": count, "integrity": "PASS" if bad is None else f"FAIL:{bad}", "sqlite_integrity": integrity}, ensure_ascii=False))


if __name__ == "__main__":
    main()
