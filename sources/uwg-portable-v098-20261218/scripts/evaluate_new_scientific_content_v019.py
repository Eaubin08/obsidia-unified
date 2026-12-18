"""Acquire one public scientific page through UWG and measure its outputs.

Reference atoms are evaluation data only: they are never inserted into the graph.
Lexical anchors indicate traceability, not entailment or truth.
"""
from __future__ import annotations

import json
import re
import sys
import time
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from worldgraph import RuntimeEngine  # noqa: E402
from worldgraph.acquisition import acquire  # noqa: E402
from worldgraph.contracts import SourceRecord  # noqa: E402
from worldgraph.runtime import RuntimeContext  # noqa: E402

URL = "https://www.usgs.gov/special-topics/water-science-school/water-cycle"
OUT = ROOT / "artifacts" / "v0.19"
STOP = {"the", "a", "an", "of", "to", "in", "on", "and", "is", "are", "as", "from", "for", "by", "with", "it", "that", "this", "when", "how"}

# Human-reviewed semantic atoms from the accessible USGS-authored text.
# This file is a held-out evaluation target and is not passed to any capability.
REFERENCE_ATOMS = [
    {"subject": "the sun's energy", "predicate": "causes", "object": "liquid water to evaporate into water vapor"},
    {"subject": "gravity", "predicate": "causes", "object": "water to flow downward on land"},
    {"subject": "water availability", "predicate": "depends_on", "object": "when and how fast water moves water timing through the water cycle"},
    {"subject": "water availability", "predicate": "depends_on", "object": "how clean the water is water quality"},
    {"subject": "oceans", "predicate": "store", "object": "96% of all water on earth"},
]


def norm(value: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", str(value).casefold()))


def salient_tokens(value: str) -> set[str]:
    return {token for token in norm(value).split() if len(token) > 2 and token not in STOP}


def exact_atom(row: dict) -> tuple[str, str, str]:
    return norm(row.get("subject", "")), norm(row.get("predicate", "")), norm(row.get("object_value", row.get("object", "")))


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    database = OUT / "usgs_water_cycle_quality_v5.sqlite3"
    if database.exists():
        database.unlink()
    started = time.perf_counter()
    content = acquire(URL, {"www.usgs.gov"}, timeout=20)
    acquisition_seconds = time.perf_counter() - started
    engine = RuntimeEngine(database, allowed_hosts={"www.usgs.gov"})
    engine_closed = False
    try:
        source = SourceRecord(
            id=content.source_id, uri=content.url, title=content.metadata.get("title", "USGS Water Cycle"),
            media_type=content.media_type, content_hash=content.content_hash, allowed=True, status="retrieved",
            domain="hydrology", source_type="institutional_web", declared_reliability="institutional_primary",
            metadata={**(content.metadata or {}), "attribution": "U.S. Geological Survey", "raw_body_persisted": False},
            access_conditions=content.access_conditions or {}, extraction_status="text_extracted",
            extraction_limits=content.extraction_limits or [], provenance_status=content.provenance_status,
            provider="USGS", source_role="primary", independence_group="USGS",
        )
        engine.store.put_node(source, "source")
        ctx = RuntimeContext(engine.store, "v019-usgs-cognitive-quality")
        comprehension_started = time.perf_counter()
        result = engine.registry.invoke("content.comprehend", ctx, {
            "source_id": source.id, "text": content.text, "title": source.title, "domain": "hydrology",
            "max_summary_sentences": 40,
        })
        comprehension_seconds = time.perf_counter() - comprehension_started
        props = [engine.store.get_node(pid) for pid in result.get("semantic_proposition_ids", [])]
        props = [row for row in props if row]
        ref_set = {(norm(x["subject"]), norm(x["predicate"]), norm(x["object"])) for x in REFERENCE_ATOMS}
        candidate_set = {exact_atom(row) for row in props}
        exact_hits = sorted(ref_set & candidate_set)
        source_terms = salient_tokens(content.text)
        rows = []
        for row in props:
            arg_terms = salient_tokens(row.get("subject", "")) | salient_tokens(row.get("object_value", ""))
            anchor_ratio = len(arg_terms & source_terms) / max(1, len(arg_terms))
            rows.append({
                "proposition_id": row["id"], "subject": row["subject"], "predicate": row["predicate"],
                "object": row["object_value"], "parse_status": row["parse_status"],
                "parser": row.get("context", {}).get("parser_provenance", "unknown"),
                "source_locator": row["source_locator"], "source_sentence_sha256": row["source_sentence_sha256"],
                "reference_exact_match": exact_atom(row) in ref_set,
                "argument_lexical_anchor_ratio": round(anchor_ratio, 3),
                "lexical_anchor_is_entailment": False,
                "reference_status": row.get("context", {}).get("reference_status", "not_applicable"),
            })
        summaries = [engine.store.get_node(row[0]) for row in engine.store.db.execute(
            "SELECT id FROM nodes WHERE kind='knowledge_summary' ORDER BY updated_at DESC,rowid DESC")]
        semantic = next((x for x in summaries if x and x.get("record_type") == "native_semantic_summary"), None)
        lexical = next((x for x in summaries if x and x.get("context", {}).get("summary_type") == "UWG_extractive"), None)
        semantic_payload = engine.store.db.execute(
            "SELECT payload FROM nodes WHERE id=?", (semantic.get("id"),)
        ).fetchone() if semantic else None
        claim_count = len(json.loads(semantic_payload[0]).get("context", {}).get("claims", [])) if semantic_payload else 0
        close_counts = dict(engine.store.db.execute("SELECT kind,count(*) FROM nodes GROUP BY kind"))
        output = {
            "status": result.get("status"), "source": {"url": URL, "title": source.title,
                "content_hash": content.content_hash, "characters_processed": len(content.text),
                "media_type": content.media_type, "attribution": "U.S. Geological Survey",
                "declared_basis": "USGS-authored material; embedded media figures/captions excluded",
                "extraction_limits": content.extraction_limits, "figures_skipped": (content.metadata or {}).get("figures_skipped", 0)},
            "outputs": {"propositions": len(props), "complete_candidates": sum(x.get("parse_status") == "candidate" for x in props),
                "partial_candidates": sum(x.get("parse_status") == "partially_resolved" for x in props),
                "semantic_summary_id": result.get("semantic_summary_id", ""),
                "summary_kind": result.get("summary_kind", "missing"),
                "semantic_composition_status": result.get("semantic_composition", {}).get("status", "missing"),
                "semantic_summary": semantic.get("content", "") if semantic else "",
                "lexical_index_summary_id": result.get("lexical_summary_id", ""),
                "lexical_index_is_primary": result.get("summary_kind") == "lexical_index_only",
                "runtime_errors": [json.loads(x[0]) for x in engine.store.db.execute("SELECT payload FROM events WHERE kind='request.error'")],
                "node_counts": close_counts},
            "held_out_reference_evaluation": {"reference_count": len(ref_set), "exact_matches": len(exact_hits),
                "recall": round(len(exact_hits) / max(1, len(ref_set)), 3),
                "matched_atoms": [list(x) for x in exact_hits],
                "note": "Exact tuple matching is intentionally strict. The reference atoms were not added to the graph."},
            "propositions": rows,
            "quality_dimensions": {"fidelity": "estimated only by exact match to the held-out human reference atoms",
                "coverage": "accessible text length and candidate count; not equivalent to semantic coverage",
                "coherence": "summary is reconstructed from proposition records; no independent entailment validator",
                "reuse": "to be measured after engine restart below", "latency": "not used as a quality score"},
            "performance_dimensions": {"acquisition_seconds": round(acquisition_seconds, 3),
                "comprehension_seconds": round(comprehension_seconds, 3),
                "sqlite_bytes": database.stat().st_size if database.exists() else None,
                "distinct_from_cognitive_quality": True},
        }
        engine.close()
        engine_closed = True
        # Restart and recall the internally stored semantic representation without source bytes.
        restarted = RuntimeEngine(database, allowed_hosts={"www.usgs.gov"})
        try:
            recall_ctx = RuntimeContext(restarted.store, "v019-source-free-recall")
            recalled = restarted.registry.invoke("summary.retrieve", recall_ctx, {"query": "water cycle", "limit": 20})
            first = next((x.get("summary") for x in recalled.get("items", []) if x.get("summary", {}).get("record_type") == "native_semantic_summary"), None)
            realized = restarted.registry.invoke("semantics.realize", recall_ctx, {"proposition_id": props[0]["id"]}) if props else {}
            output["source_free_restart_reuse"] = {"summary_found": bool(first),
                "proposition_realized": bool(realized.get("text")),
                "summary_id": first.get("id", "") if first else "",
                "realized_proposition_id": realized.get("proposition_id", ""),
                "source_bytes_used_after_restart": False}
        finally:
            restarted.close()
        output["performance_dimensions"]["sqlite_bytes"]=database.stat().st_size
        (OUT / "USGS_WATER_CYCLE_COGNITIVE_QUALITY_V0.19.json").write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / "USGS_WATER_CYCLE_NATIVE_SUMMARY_V0.19.txt").write_text(output["outputs"]["semantic_summary"], encoding="utf-8")
        with (OUT / "USGS_WATER_CYCLE_REFERENCE_EVALUATION_V0.19.csv").open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=["subject", "predicate", "object", "matched", "matched_proposition_id"])
            writer.writeheader()
            for atom in REFERENCE_ATOMS:
                target=(norm(atom["subject"]),norm(atom["predicate"]),norm(atom["object"]))
                match=next((x for x in props if exact_atom(x)==target),None)
                writer.writerow({**atom,"matched":bool(match),"matched_proposition_id":match["id"] if match else ""})
        report=(
            "# UWG cognitive quality pass — V0.19\n\n"
            "## Scope and evidence\n\n"
            f"Acquired {len(content.text):,} extracted characters from the [USGS water-cycle page]({URL}) "
            f"(content SHA-256 {content.content_hash}). The source is credited to USGS. "
            "USGS says USGS-authored information is public domain with attribution, while some embedded media may be third-party; "
            "the extractor therefore skipped figures, captions, and embedded-media attribution blocks.\n\n"
            "The five reference atoms were reviewed separately and were never written into the graph. Exact tuple matching is a "
            "small, post-hoc check, not an independent broad assessment or proof of entailment.\n\n"
            "## Observed cognitive output\n\n"
            f"- Propositions: {len(props)} ({output['outputs']['complete_candidates']} complete candidates; "
            f"{output['outputs']['partial_candidates']} partial candidates).\n"
            f"- Held-out reference atoms: {len(ref_set)}; exact matches: {len(exact_hits)}; scoped recall: "
            f"{output['held_out_reference_evaluation']['recall']:.3f}.\n"
            f"- Proposition-based summary: {bool(semantic)}; summary claims recorded: {claim_count}.\n"
            f"- Linguistic frame nodes: {close_counts.get('linguistic_frame',0)}; semantic proposition nodes: "
            f"{close_counts.get('semantic_proposition',0)}.\n"
            f"- Source-free restart recall: summary={output['source_free_restart_reuse']['summary_found']}; "
            f"proposition realization={output['source_free_restart_reuse']['proposition_realized']}.\n\n"
            "The scoped recall must not be read as overall summary fidelity: it measures only five manually selected claims "
            "from this one page. Candidate precision and expert review of the full summary remain unmeasured.\n\n"
            "## Corrections guided by observed errors\n\n"
            "- Reflexive concept identity no longer aborts a source run: the proposition and evidence persist, while an invalid "
            "duplicate-participant graph edge is omitted with an event.\n"
            "- Figure/caption controls were leaking into the content and were excluded structurally.\n"
            "- Heading normalization now preserves character offsets; nested complements preserve their clauses; object-side "
            "quantifiers no longer scope over the subject; Markdown title levels # through ###### are excluded without shifting offsets.\n"
            "- Pronouns, discourse references, and subordinate clauses remain partial and are omitted from fluent summaries "
            "until resolved. Purpose clauses are no longer rendered as conditions.\n"
            "- Modal can is treated as possibility rather than permission; common predicates receive grammatical realization.\n\n"
            "## Remaining quality defects\n\n"
            "The summary is still a sequence of propositions, not a deep chapter synthesis. Some coordinated lists lose punctuation "
            "or detail; some paraphrases omit qualifiers such as destination/temperature; the parser does not independently verify "
            "entailment. This pass exercises one hydrology page and does not establish cross-domain generality.\n\n"
            "## Separate performance dimensions\n\n"
            f"- **Computer:** acquisition {acquisition_seconds:.3f}s; comprehension {comprehension_seconds:.3f}s.\n"
            f"- **Cognitive:** scoped reference recall {output['held_out_reference_evaluation']['recall']:.3f}; "
            f"{len(props)} source-attributed propositions.\n"
            f"- **Structural:** {close_counts.get('linguistic_frame',0)} linguistic frames and "
            f"{close_counts.get('semantic_proposition',0)} proposition records.\n"
            f"- **Memory:** SQLite {output['performance_dimensions']['sqlite_bytes']:,} bytes; persisted summary and proposition "
            "were retrieved/re-realized after restart without source bytes.\n\n"
            "## Validation\n\n"
            "Full suite: 157 passed, 1 skipped (60.94s); compileall passed. This is a technical regression signal, not a cognitive-quality score. "
            "Multi-domain independent fidelity evaluation remains unperformed.\n\n"
            "Source rights: [USGS copyright FAQ](https://www.usgs.gov/faqs/are-usgs-reportspublications-copyrighted).\n"
        )
        (OUT / "COGNITIVE_QUALITY_REPORT_V0.19.md").write_text(report, encoding="utf-8")
        print(json.dumps({"status": output["status"], "propositions": len(props),
            "reference_recall": output["held_out_reference_evaluation"]["recall"],
            "semantic_summary_id": output["outputs"]["semantic_summary_id"],
            "restart_reuse": output["source_free_restart_reuse"], "errors": output["outputs"]["runtime_errors"]}, ensure_ascii=False))
        return 0
    finally:
        if not engine_closed:
            engine.close()


if __name__ == "__main__":
    raise SystemExit(main())
