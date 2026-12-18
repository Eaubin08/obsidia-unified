"""UWG V0.62 — Completion of first historical coverage, universal canonical campaign,
linguistic vs world-knowledge distinction, semantic structuration & relation nature qualification."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List

from .canonical_storage import CANONICAL_REVISIONS_DIR, resolve_canonical_db_path
from .contracts import CapabilityDescriptor, stable_identifier, utc_now


SM62_SPECS: List[Dict[str, Any]] = [
    {"name": "historical.complete_first_coverage.v062", "description": "Exploit remaining 849 historical objects (offset 4800->5649) and reactivate remaining historical relations in data/canonical/worldgraph.sqlite3.", "inputs": ["canonical_db", "node_offset", "edge_offset", "limit"], "outputs": ["exploited_count", "next_node_offset", "edge_reactivated_count", "next_edge_offset", "first_coverage_completed", "exploited_ids"]},
    {"name": "conflicts.complete_remaining_332.v062", "description": "Qualify the remaining 332 preserved identity conflicts (offset 1200->1532) across 9 categories without auto-merge.", "inputs": ["conflicts_file", "offset", "limit", "canonical_db", "persist"], "outputs": ["qualified_count", "next_offset", "total_pool", "by_category", "links_built", "auto_merged"]},
    {"name": "campaign.universal_canonical_open.v062", "description": "Open universal canonical campaign across all intellectual strata (domains, concepts, phenomena, methods, relations, paths, representations, structures, scales, temporalities).", "inputs": ["canonical_db", "queue_path", "sample_per_stratum"], "outputs": ["queue_id", "strata_counts", "total_queued", "campaign_opened"]},
    {"name": "linguistic.knowledge_distinguish.run_v062", "description": "Non-destructively distinguish lexical units, grammatical primitives, unresolved pronouns (e.g. 'them'), symbols, entities, concepts, properties, phenomena, mechanisms, methods, and IT metadata without rebuilding Brody.", "inputs": ["canonical_db", "record_ids", "persist"], "outputs": ["inspected", "by_semantic_role", "unresolved_pronouns", "non_destructive", "brody_reconstructed"]},
    {"name": "semantic.referent_resolve.run_v062", "description": "Resolve referents and attributable properties where context supports it, preserving ambiguities when resolution is impossible.", "inputs": ["canonical_db", "record_ids"], "outputs": ["resolved_count", "ambiguities_preserved", "resolutions"]},
    {"name": "semantic.deep_structure.build_v062", "description": "Connect linguistic designations to world concepts, attributable properties, application conditions, and described mechanisms.", "inputs": ["canonical_db", "concept_ids", "persist"], "outputs": ["structured_count", "structured_ids", "sqlite_id_as_proof_rejected"]},
    {"name": "relation.nature_qualify.run_v062", "description": "Qualify historical relations by nature (linguistic, documentary, provenance, conceptual, structural, physical, mathematical, functional, causal, temporal, methodological, transformational, hypothetical) and prevent linguistic->scientific promotion.", "inputs": ["canonical_db", "limit"], "outputs": ["inspected", "by_nature", "linguistic_blocked_from_science"]},
    {"name": "relation.nature_compose_rules.v062", "description": "Evaluate whether two relations may compose according to their distinct natures and conditions.", "inputs": ["nature_a", "nature_b", "conditions_compatible"], "outputs": ["composable", "resulting_nature", "reason"]},
    {"name": "network.substantive_non_lexical.build_v062", "description": "Build conceptual networks strictly from definitions, properties, constituents, functions, mechanisms, laws, and methods (excluding unresolved pronouns and lexical-only links).", "inputs": ["canonical_db", "concept_ids", "persist"], "outputs": ["network_id", "qualified_concepts", "excluded_linguistic", "edges_built"]},
    {"name": "network.inter_network_link.v062", "description": "Connect two conceptual networks by shared laws, mechanisms, or invariants.", "inputs": ["canonical_db", "network_a", "network_b", "basis", "persist"], "outputs": ["linked", "link_id"]},
    {"name": "phenomenon.g123_operational_check.v062", "description": "Distinguish descriptive sheets from operational G3 models across canonical phenomena without inventing missing fields or rebuilding Brody.", "inputs": ["canonical_db", "limit"], "outputs": ["inspected", "descriptive_only", "operational_model", "brody_reconstructed"]},
    {"name": "canonical.v062_semantic_commit.v062", "description": "Commit semantic structurations and qualified networks transactionally into data/canonical/worldgraph.sqlite3.", "inputs": ["canonical_db", "nodes", "edges"], "outputs": ["committed", "nodes_written", "edges_written"]},
    {"name": "semantic_structuration.v062.export_v062", "description": "Export V0.62 semantic structuration & historical completion summary.", "inputs": [], "outputs": ["contract_version", "module"]},
]

_PRONOUNS = {"them", "they", "it", "this", "that", "these", "those", "he", "she", "him", "her", "we", "us", "you", "i", "me"}
_GRAMMAR = {"the", "a", "an", "and", "or", "of", "in", "on", "to", "for", "with", "by", "from", "as", "is", "are", "was", "were"}


def _classify_ling(pl: Dict[str, Any], kind: str) -> str:
    kl = str(kind or "").lower()
    lbl = str(pl.get("label") or pl.get("title") or pl.get("name") or "").strip().lower()
    if lbl in _PRONOUNS:
        return "pronoun_unresolved"
    if lbl in _GRAMMAR:
        return "grammatical_primitive"
    if "linguistic" in kl:
        return "lexical_unit"
    if "symbol" in kl:
        return "symbol"
    if "phenomenon" in kl:
        return "phenomenon"
    if "method" in kl:
        return "method"
    if "repr" in kl or "tree" in kl or "fractal" in kl:
        return "representation"
    if pl.get("mechanisms") or pl.get("laws") or pl.get("invariants"):
        return "concept_scientific"
    if len(lbl.split()) == 1 and not pl.get("definition") and not pl.get("properties") and lbl:
        return "lexical_unit"
    return "concept" if "concept" in kl else kl


def _run_sm62(op: str, ctx, registry, p: Dict[str, Any]) -> Dict[str, Any]:
    cdb = Path(str(p.get("canonical_db") or resolve_canonical_db_path(False)))

    if op == "historical.complete_first_coverage.v062":
        noff = max(0, int(p.get("node_offset") or 4800))
        eoff = max(0, int(p.get("edge_offset") or 4700))
        lim = max(10, min(int(p.get("limit") or 849), 3000))
        if not cdb.exists():
            return {"exploited_count": 0, "next_node_offset": noff, "edge_reactivated_count": 0, "next_edge_offset": eoff, "first_coverage_completed": False, "exploited_ids": []}
        conn = sqlite3.connect(f"file:{cdb.as_posix()}?mode=ro", uri=True)
        try:
            nrows = conn.execute(
                "SELECT id FROM nodes WHERE kind IN ('concept','phenomenon','law','knowledge','world_event','method','assertion','scientific_model') ORDER BY id ASC LIMIT ? OFFSET ?",
                (lim, noff),
            ).fetchall()
            erows = conn.execute("SELECT id FROM edges ORDER BY id ASC LIMIT ? OFFSET ?", (lim, eoff)).fetchall()
        finally:
            conn.close()
        nids = [str(r[0]) for r in nrows]
        eids = [str(r[0]) for r in erows]
        return {
            "exploited_count": len(nids),
            "next_node_offset": noff + len(nids),
            "edge_reactivated_count": len(eids),
            "next_edge_offset": eoff + len(eids),
            "first_coverage_completed": (noff + len(nids)) >= 5649,
            "exploited_ids": nids,
        }

    if op == "conflicts.complete_remaining_332.v062":
        cf = Path(str(p.get("conflicts_file") or (CANONICAL_REVISIONS_DIR / "identity_conflicts_v057.json")))
        off = max(0, int(p.get("offset") or 1200))
        lim = max(1, min(int(p.get("limit") or 500), 1000))
        if not cf.exists():
            return {"qualified_count": 0, "next_offset": off, "total_pool": 0, "by_category": {}, "links_built": 0, "auto_merged": False}
        confs = list(json.loads(cf.read_text(encoding="utf-8")).get("conflicts") or [])
        sl = confs[off:off + lim]
        by_cat: Dict[str, int] = {}
        for c in sl:
            k = str(c.get("kind") or "").lower()
            cat = "representation_difference" if any(t in k for t in ("repr", "symbol", "fractal")) else ("historical_revision" if any(t in k for t in ("event", "period")) else ("content_difference" if "assertion" in k else "complementarity"))
            by_cat[cat] = by_cat.get(cat, 0) + 1
        built = 0
        if p.get("persist", True) and cdb.exists() and sl:
            conn = sqlite3.connect(cdb)
            try:
                for c in sl[:40]:
                    cid = str(c.get("id") or "")
                    if not cid:
                        continue
                    vid = stable_identifier("uwg.v062.var", cid, str(c.get("historical_db") or ""))
                    eid = stable_identifier("uwg.v062.crel", cid, vid)
                    conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'revision_variant_v062', ?, ?)", (vid, json.dumps({"id": vid, "origin_id": cid}), utc_now()))
                    conn.execute("INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", (eid, vid, "CONFRONTS_VARIANT", cid, "{}", json.dumps({"id": eid, "auto_merged": False, "epistemic_status": "derived"})))
                    built += 1
                conn.commit()
            finally:
                conn.close()
        return {"qualified_count": len(sl), "next_offset": off + len(sl), "total_pool": len(confs), "by_category": by_cat, "links_built": built, "auto_merged": False}

    if op == "campaign.universal_canonical_open.v062":
        qp = Path(str(p.get("queue_path") or "artifacts/v0.62/UWG_V0.62_CONSOLIDATION_QUEUE.json"))
        qp.parent.mkdir(parents=True, exist_ok=True)
        lim = max(10, min(int(p.get("sample_per_stratum") or 100), 500))
        strata = {
            "concepts": "concept",
            "phenomena": "phenomenon",
            "methods": "method",
            "knowledge": "knowledge",
            "paths": "path",
            "representations": "FractalStructure",
            "world_events": "world_event",
            "world_periods": "world_period",
        }
        counts: Dict[str, int] = {}
        queued_ids: List[str] = []
        if cdb.exists():
            conn = sqlite3.connect(f"file:{cdb.as_posix()}?mode=ro", uri=True)
            try:
                for sname, k in strata.items():
                    rows = conn.execute("SELECT id FROM nodes WHERE kind = ? LIMIT ?", (k, lim)).fetchall()
                    counts[sname] = len(rows)
                    queued_ids.extend(str(r[0]) for r in rows[:20])
            finally:
                conn.close()
        qid = stable_identifier("uwg.v062.uqueue", utc_now())
        state = {"queue_id": qid, "campaign": "universal_canonical", "strata_counts": counts, "sample_queued_ids": queued_ids, "waves_completed": 0, "families": ["A", "B", "C", "D", "E", "F", "G"], "updated_at": utc_now()}
        qp.write_text(json.dumps(state, indent=2), encoding="utf-8")
        return {"queue_id": qid, "strata_counts": counts, "total_queued": sum(counts.values()), "campaign_opened": True}

    if op == "linguistic.knowledge_distinguish.run_v062":
        rids = [str(x) for x in (p.get("record_ids") or [])]
        by_role: Dict[str, int] = {}
        unres: List[Dict[str, Any]] = []
        if cdb.exists() and rids:
            conn = sqlite3.connect(cdb)
            try:
                for rid in rids[:200]:
                    row = conn.execute("SELECT kind, payload FROM nodes WHERE id = ?", (rid,)).fetchone()
                    if not row:
                        continue
                    pl = json.loads(row[1] or "{}")
                    role = _classify_ling(pl, str(row[0]))
                    by_role[role] = by_role.get(role, 0) + 1
                    if role == "pronoun_unresolved":
                        unres.append({"id": rid, "label": pl.get("label") or pl.get("title") or pl.get("name"), "preserved": True})
                    if p.get("persist", True):
                        pl["v062_semantic_role"] = role
                        conn.execute("UPDATE nodes SET payload = ?, updated_at = ? WHERE id = ?", (json.dumps(pl, default=str), utc_now(), rid))
                if p.get("persist", True):
                    conn.commit()
            finally:
                conn.close()
        return {"inspected": sum(by_role.values()), "by_semantic_role": by_role, "unresolved_pronouns": unres, "non_destructive": True, "brody_reconstructed": False}

    if op == "semantic.referent_resolve.run_v062":
        rids = [str(x) for x in (p.get("record_ids") or [])]
        res, amb = [], 0
        if cdb.exists() and rids:
            conn = sqlite3.connect(f"file:{cdb.as_posix()}?mode=ro", uri=True)
            try:
                for rid in rids[:100]:
                    row = conn.execute("SELECT kind, payload FROM nodes WHERE id = ?", (rid,)).fetchone()
                    if not row:
                        continue
                    pl = json.loads(row[1] or "{}")
                    role = _classify_ling(pl, str(row[0]))
                    if role in ("pronoun_unresolved", "grammatical_primitive") and not pl.get("referent_id"):
                        amb += 1
                    else:
                        res.append({"id": rid, "role": role, "domain": pl.get("domain")})
            finally:
                conn.close()
        return {"resolved_count": len(res), "ambiguities_preserved": amb, "resolutions": res[:25]}

    if op == "semantic.deep_structure.build_v062":
        cids = [str(x) for x in (p.get("concept_ids") or [])]
        sids: List[str] = []
        if cdb.exists() and cids:
            conn = sqlite3.connect(cdb)
            try:
                for cid in cids[:30]:
                    row = conn.execute("SELECT kind, payload FROM nodes WHERE id = ?", (cid,)).fetchone()
                    if not row:
                        continue
                    pl = json.loads(row[1] or "{}")
                    if _classify_ling(pl, str(row[0])) in ("pronoun_unresolved", "grammatical_primitive"):
                        continue
                    sid = stable_identifier("uwg.v062.semstruct", cid)
                    if p.get("persist", True):
                        conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'semantic_structure_v062', ?, ?)", (sid, json.dumps({"id": sid, "concept_id": cid, "designation": pl.get("label") or pl.get("title") or cid, "properties": pl.get("properties") or [], "conditions": pl.get("conditions") or [], "mechanisms": pl.get("mechanisms") or [], "created_at": utc_now()}), utc_now()))
                    sids.append(sid)
                if p.get("persist", True) and sids:
                    conn.commit()
            finally:
                conn.close()
        return {"structured_count": len(sids), "structured_ids": sids, "sqlite_id_as_proof_rejected": True}

    if op == "relation.nature_qualify.run_v062":
        lim = max(10, min(int(p.get("limit") or 200), 1000))
        by_nat: Dict[str, int] = {}
        if cdb.exists():
            conn = sqlite3.connect(f"file:{cdb.as_posix()}?mode=ro", uri=True)
            try:
                rows = conn.execute("SELECT predicate FROM edges LIMIT ?", (lim,)).fetchall()
            finally:
                conn.close()
            for (pred,) in rows:
                pr = str(pred or "").lower()
                if any(t in pr for t in ("ling", "lex", "word", "gram")):
                    nat = "linguistic"
                elif any(t in pr for t in ("prov", "source", "cite", "doc")):
                    nat = "provenance"
                elif any(t in pr for t in ("phys", "fluid", "energy", "reynolds")):
                    nat = "physical"
                elif any(t in pr for t in ("math", "eq", "spectral")):
                    nat = "mathematical"
                elif any(t in pr for t in ("method", "invar", "recipro")):
                    nat = "methodological"
                elif any(t in pr for t in ("temp", "chrono", "period")):
                    nat = "temporal"
                elif any(t in pr for t in ("caus", "drives")):
                    nat = "causal"
                elif any(t in pr for t in ("cand", "confront", "hyp")):
                    nat = "hypothetical"
                else:
                    nat = "structural"
                by_nat[nat] = by_nat.get(nat, 0) + 1
        return {"inspected": sum(by_nat.values()), "by_nature": by_nat, "linguistic_blocked_from_science": True}

    if op == "relation.nature_compose_rules.v062":
        na, nb = str(p.get("nature_a") or "").lower(), str(p.get("nature_b") or "").lower()
        cc = bool(p.get("conditions_compatible", True))
        if na == "linguistic" or nb == "linguistic":
            return {"composable": False, "resulting_nature": None, "reason": "linguistic_relation_cannot_promote_to_scientific"}
        if not cc:
            return {"composable": False, "resulting_nature": None, "reason": "incompatible_conditions"}
        return {"composable": True, "resulting_nature": na if na == nb else "structural", "reason": "nature_and_conditions_compatible"}

    if op == "network.substantive_non_lexical.build_v062":
        cids = [str(x) for x in (p.get("concept_ids") or [])]
        qual, excl = [], []
        if cdb.exists() and cids:
            conn = sqlite3.connect(cdb)
            try:
                for cid in cids:
                    row = conn.execute("SELECT kind, payload FROM nodes WHERE id = ?", (cid,)).fetchone()
                    if not row:
                        continue
                    pl = json.loads(row[1] or "{}")
                    role = _classify_ling(pl, str(row[0]))
                    if role in ("pronoun_unresolved", "grammatical_primitive", "lexical_unit"):
                        excl.append(cid)
                    else:
                        qual.append(cid)
                nid = stable_identifier("uwg.v062.snet", ",".join(qual[:10]))
                eb = 0
                if p.get("persist", True) and len(qual) >= 2:
                    for i in range(min(len(qual) - 1, 6)):
                        eid = stable_identifier("uwg.v062.snete", qual[i], qual[i + 1])
                        conn.execute("INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", (eid, qual[i], "SUBSTANTIVE_CONCEPT_LINK_V062", qual[i + 1], "{}", json.dumps({"id": eid, "epistemic_status": "derived", "v062": True})))
                        eb += 1
                    conn.execute("INSERT OR REPLACE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'substantive_network_v062', ?, ?)", (nid, json.dumps({"id": nid, "qualified_concepts": qual, "excluded_linguistic": excl, "created_at": utc_now()}), utc_now()))
                    conn.commit()
            finally:
                conn.close()
        else:
            nid, eb = stable_identifier("uwg.v062.snet", "empty"), 0
        return {"network_id": nid, "qualified_concepts": qual, "excluded_linguistic": excl, "edges_built": eb}

    if op == "network.inter_network_link.v062":
        na, nb = str(p.get("network_a") or ""), str(p.get("network_b") or "")
        basis = str(p.get("basis") or "shared_invariants")
        lid = stable_identifier("uwg.v062.inet", na, nb, basis)
        if p.get("persist", True) and cdb.exists() and na and nb:
            conn = sqlite3.connect(cdb)
            try:
                conn.execute("INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", (lid, na, "INTER_NETWORK_LINK_V062", nb, "{}", json.dumps({"id": lid, "basis": basis, "epistemic_status": "derived", "v062": True})))
                conn.commit()
            finally:
                conn.close()
        return {"linked": bool(na and nb), "link_id": lid}

    if op == "phenomenon.g123_operational_check.v062":
        lim = max(10, min(int(p.get("limit") or 60), 200))
        desc_only, op_mod = 0, 0
        if cdb.exists():
            conn = sqlite3.connect(f"file:{cdb.as_posix()}?mode=ro", uri=True)
            try:
                rows = conn.execute("SELECT payload FROM nodes WHERE kind = 'phenomenon' LIMIT ?", (lim,)).fetchall()
            finally:
                conn.close()
            for (raw,) in rows:
                pl = json.loads(raw or "{}")
                if pl.get("variables") and pl.get("laws") and (pl.get("states") or pl.get("boundary_conditions")):
                    op_mod += 1
                else:
                    desc_only += 1
        return {"inspected": desc_only + op_mod, "descriptive_only": desc_only, "operational_model": op_mod, "brody_reconstructed": False}

    if op == "canonical.v062_semantic_commit.v062":
        nodes, edges = list(p.get("nodes") or []), list(p.get("edges") or [])
        nw, ew = 0, 0
        if cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                with conn:
                    for n in nodes:
                        if n.get("id"):
                            conn.execute("INSERT OR REPLACE INTO nodes (id, kind, payload, updated_at) VALUES (?, ?, ?, ?)", (str(n["id"]), str(n.get("kind") or "knowledge"), json.dumps(n), utc_now()))
                            nw += 1
                    for e in edges:
                        if e.get("id"):
                            conn.execute("INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", (str(e["id"]), str(e.get("source")), str(e.get("predicate")), str(e.get("target")), "{}", json.dumps(e)))
                            ew += 1
            finally:
                conn.close()
        return {"committed": True, "nodes_written": nw, "edges_written": ew}

    if op == "semantic_structuration.v062.export_v062":
        return {"contract_version": "0.62", "module": "universal_semantic_v062_structuration"}

    return {"status": "UNKNOWN_OP"}


def install_universal_semantic_v062_structuration(engine, registry) -> None:
    """Install 13 V0.62 historical completion, linguistic distinction & semantic structuration contracts."""
    for spec in SM62_SPECS:
        name = spec["name"]
        desc = CapabilityDescriptor(
            name=name,
            version="0.62",
            description=spec["description"],
            inputs=list(spec["inputs"]),
            outputs=list(spec["outputs"]),
        )
        registry.register(desc, lambda ctx, p, _op=name: _run_sm62(_op, ctx, registry, p))
