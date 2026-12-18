"""Resume the V0.29 chronology build on the canonical candidate SQLite graph.

Source pages are processed through the existing world.query acquisition path;
the licensed ICS Turtle adapter materializes structured period records. Source
text is transient and is never copied into this repository or graph payloads.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from worldgraph.contracts import WorldGraphRequest
from worldgraph.runtime import RuntimeContext, RuntimeEngine


ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "artifacts/v0.29/uwg_v029_candidate.sqlite3"
QUEUE = ROOT / "artifacts/v0.29/HISTORICAL_WORLD_TIMELINE_QUEUE_V0.29.json"
ICS_URL = "https://github.com/i-c-stratigraphy/chart/commit/6c565a046be6b2e8e9a9a7c59251e8c4991bd1af"
NASA_TERMS = "https://www.nasa.gov/nasa-brand-center/images-and-media/"
USGS_TERMS = "https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits"
CC_BY = "https://creativecommons.org/licenses/by/4.0/"

SOURCES = [
    {"id": "nasa-universe-overview", "url": "https://science.nasa.gov/universe/overview/", "domain": "cosmology",
     "provider": "NASA Science", "license": "NASA factual text generally reusable under media guidelines; third-party items excluded",
     "terms_url": NASA_TERMS, "role": "primary"},
    {"id": "nasa-early-universe", "url": "https://science.nasa.gov/mission/webb/early-universe/", "domain": "astronomy",
     "provider": "NASA Science / Webb", "license": "NASA factual text generally reusable under media guidelines; third-party items excluded",
     "terms_url": NASA_TERMS, "role": "primary"},
    {"id": "usgs-modern-timescales", "url": "https://ngmdb.usgs.gov/Geolex/stratres/timescales", "domain": "earth_sciences",
     "provider": "U.S. Geological Survey", "license": "USGS-authored text is public domain; separately copyrighted media excluded",
     "terms_url": USGS_TERMS, "role": "primary"},
    {"id": "usgs-geologic-time-introduction", "url": "https://www.usgs.gov/youth-and-education-in-science/introduction", "domain": "earth_sciences",
     "provider": "U.S. Geological Survey", "license": "USGS-authored text is public domain; separately copyrighted media excluded",
     "terms_url": USGS_TERMS, "role": "primary"},
    {"id": "usgs-geotime", "url": "https://pubs.usgs.gov/gip/geotime/geotime.html", "domain": "earth_sciences",
     "provider": "U.S. Geological Survey", "license": "USGS-authored text is public domain; separately copyrighted media excluded",
     "terms_url": USGS_TERMS, "role": "primary"},
    {"id": "nasa-solar-system-formation", "url": "https://science.nasa.gov/solar-system/solar-system-facts/", "domain": "astronomy",
     "provider": "NASA Science", "license": "NASA factual text generally reusable under media guidelines; third-party items excluded",
     "terms_url": NASA_TERMS, "role": "primary"},
    {"id": "usgs-pangaea-history", "url": "https://pubs.usgs.gov/gip/dynamic/historical.html", "domain": "earth_sciences",
     "provider": "U.S. Geological Survey", "license": "USGS-authored text is public domain; third-party media excluded",
     "terms_url": USGS_TERMS, "role": "primary"},
    {"id": "plos-stromatolite-review", "url": "https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0053497", "domain": "biology_and_earth_sciences",
     "provider": "PLOS ONE", "license": "Creative Commons Attribution (CC BY); attribution retained",
     "terms_url": "https://journals.plos.org/plosone/s/licenses-and-copyright", "role": "primary"},
]


def _save_queue(queue: dict[str, Any]) -> None:
    QUEUE.write_text(json.dumps(queue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _frame(engine: RuntimeEngine, name: str, kind: str, unit: str, *, direction: str,
           origin: str, sources: list[str], calendar: str | None = None):
    context = RuntimeContext(engine.store, "uwg-v029-chronology-frame")
    return engine.registry.invoke("timeline.frame.create", context, {
        "name": name, "kind": kind, "unit": unit, "direction": direction,
        "origin": origin, "reference_epoch": origin, "calendar": calendar,
        "source_ids": list(dict.fromkeys(source for source in sources if source)),
        "precision": "Use source statement precision; unknown bounds remain unquantified.",
    })


def _related_ids(engine: RuntimeEngine, terms: list[str]) -> list[str]:
    allowed = ["concept", "phenomenon", "knowledge", "entity", "assertion", "mathematical_expression"]
    found: list[str] = []
    for term in terms:
        for item in engine.store.search(term, limit=8, kinds=allowed):
            searchable = " ".join(str(item.get(key, "")) for key in ("label", "title", "name", "subject", "content", "definition")).casefold()
            if term.casefold() in searchable:
                found.append(str(item["id"]))
                break
    return list(dict.fromkeys(found))


def _record_event(engine: RuntimeEngine, *, title: str, description: str, domain: str,
                  frame_id: str, source_id: str, start: Any = None, end: Any = None,
                  precision: str, status: str = "asserted_in_source", record_type: str = "world_event",
                  assertion_kind: str = "historical_description", source_locator: str = "",
                  related_terms: list[str] | None = None, event_time: str = "",
                  observation_time: dict[str, Any] | None = None,
                  confirmation_or_revision_time: dict[str, Any] | None = None,
                  uncertainty_model: str = "unquantified") -> dict[str, Any]:
    context = RuntimeContext(engine.store, "uwg-v029-chronology-event")
    payload = {
        "title": title, "description": description, "domain": domain, "frame_id": frame_id,
        "start": start, "end": end, "precision": precision, "uncertainty_model": uncertainty_model,
        "source_ids": [source_id], "source_locator": source_locator,
        "epistemic_status": status, "assertion_kind": assertion_kind, "record_type": record_type,
        "event_time": event_time,
        "related_record_ids": _related_ids(engine, related_terms or []),
    }
    if observation_time is not None:
        payload["observation_time"] = observation_time
    if confirmation_or_revision_time is not None:
        payload["confirmation_or_revision_time"] = confirmation_or_revision_time
    return engine.registry.invoke("timeline.event.record", context, payload)


def run() -> dict[str, Any]:
    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    hosts = {"science.nasa.gov", "ngmdb.usgs.gov", "www.usgs.gov", "pubs.usgs.gov", "raw.githubusercontent.com", "journals.plos.org"}
    engine = RuntimeEngine(str(DB), allowed_hosts=hosts)
    try:
        policies = {
            "science.nasa.gov": ("NASA factual text generally reusable; third-party material excluded", NASA_TERMS, "NASA Science"),
            "ngmdb.usgs.gov": ("USGS-authored text public domain; third-party material excluded", USGS_TERMS, "U.S. Geological Survey"),
            "www.usgs.gov": ("USGS-authored text public domain; third-party material excluded", USGS_TERMS, "U.S. Geological Survey"),
            "pubs.usgs.gov": ("USGS-authored text public domain; third-party material excluded", USGS_TERMS, "U.S. Geological Survey"),
            "raw.githubusercontent.com": ("CC BY 4.0", CC_BY, "International Commission on Stratigraphy"),
            "journals.plos.org": ("CC BY article license; article-specific attribution retained", "https://journals.plos.org/plosone/s/licenses-and-copyright", "PLOS ONE"),
        }
        for host, (license_name, terms, provider) in policies.items():
            engine.source_registry.register(host, license=license_name, terms_url=terms, provider=provider,
                attribution=provider, independence_group=provider, source_role="primary")

        run_state = queue.setdefault("construction_execution", {"started_at": None, "sources": {}, "timeline_import": None, "events": []})
        run_state["status"] = "IN_PROGRESS"
        run_state["started_at"] = run_state.get("started_at") or __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat()
        _save_queue(queue)

        if not (run_state.get("timeline_import") or {}).get("period_count"):
            context = RuntimeContext(engine.store, "uwg-v029-ics-chart-import", metadata={
                "allowed_hosts": engine.allowed_hosts, "source_registry": engine.source_registry,
            })
            try:
                imported = engine.registry.invoke("timeline.import_ics_chart", context, {})
                run_state["timeline_import"] = imported
            except Exception as exc:
                run_state["timeline_import"] = {"status": "BLOCKED", "error_type": type(exc).__name__, "error": str(exc)}
            _save_queue(queue)

        for item in SOURCES:
            prior = run_state["sources"].get(item["id"], {})
            if prior.get("status") in {"ACQUIRED", "REUSED"} and prior.get("source_id") and engine.store.node_kind(prior["source_id"]) == "source":
                continue
            host = item["url"].split("/", 3)[2]
            engine.source_registry.register(host, license=item["license"], terms_url=item["terms_url"], provider=item["provider"],
                attribution=item["provider"], independence_group=item["provider"], source_role=item["role"])
            request = WorldGraphRequest(query=f"Acquire and structure source for UWG chronological world knowledge: {item['id']}",
                mode="acquire", source_urls=[item["url"]], context={"domain": item["domain"], "comprehension_max_characters": 90000,
                    "source_reuse_ttl_days": 365, "confront_sources": False})
            response = engine.handle(request)
            journey = response.journey if isinstance(response.journey, dict) else {}
            source_ids = list(dict.fromkeys([*journey.get("new_acquisition_source_ids", []), *journey.get("reused_source_ids", [])]))
            if not source_ids:
                source_ids = [record["id"] for record in response.records if record.get("uri") == item["url"] and record.get("allowed")]
            source_id = next((sid for sid in source_ids if engine.store.node_kind(sid) == "source"), "")
            status = "ACQUIRED" if response.status == "ok" and source_id else "BLOCKED"
            if source_id and journey.get("reused_source_ids") and not journey.get("new_acquisition_source_ids"):
                status = "REUSED"
            run_state["sources"][item["id"]] = {
                "status": status, "url": item["url"], "domain": item["domain"], "source_id": source_id,
                "source_hash": engine.store.get_node(source_id).get("content_hash") if source_id else "",
                "source_title": engine.store.get_node(source_id).get("title") if source_id else "",
                "record_change_count": len(response.graph_changes), "limitations": list(response.limitations),
                "error_or_answer": response.answer[:600] if response.status != "ok" else "",
                "raw_source_persisted": False,
            }
            queue_item_id = "cosmology-deep-time" if item["domain"] in {"cosmology", "astronomy"} else "earth-geologic-time"
            queue_item = next((entry for entry in queue.get("items", []) if entry.get("id") == queue_item_id), None)
            if queue_item is not None:
                queue_item.setdefault("execution", {})[item["id"]] = run_state["sources"][item["id"]]
                if status in {"ACQUIRED", "REUSED"}:
                    queue_item["status"] = "ACQUIRED_PARTIAL"
            _save_queue(queue)

        src = {key: value.get("source_id", "") for key, value in run_state["sources"].items() if value.get("status") in {"ACQUIRED", "REUSED"}}
        ids = {key: value for key, value in src.items() if value}
        context = RuntimeContext(engine.store, "uwg-v029-nasa-usgs-world-events")
        cosmic_frame = _frame(engine, "Cosmic age after the Big Bang", "cosmic_age", "year", direction="ascending",
            origin="Big Bang", sources=[ids.get("nasa-universe-overview", ""), ids.get("nasa-early-universe", "")]) if ids.get("nasa-universe-overview") else None
        seconds_frame = _frame(engine, "Elapsed seconds after the Big Bang", "cosmic_elapsed_time", "second", direction="ascending",
            origin="Big Bang", sources=[ids["nasa-universe-overview"]]) if ids.get("nasa-universe-overview") else None
        bp_frame = _frame(engine, "Years before present", "geologic_and_cosmic_age", "year", direction="descending",
            origin="present", sources=[sid for sid in (ids.get("nasa-universe-overview"), ids.get("usgs-geologic-time-introduction")) if sid]) if ids.get("nasa-universe-overview") or ids.get("usgs-geologic-time-introduction") else None
        ce_frame = _frame(engine, "Gregorian calendar year CE", "calendar_year", "year", direction="ascending",
            origin="1 CE", calendar="proleptic Gregorian", sources=[sid for sid in (ids.get("nasa-early-universe"), ids.get("usgs-modern-timescales")) if sid]) if ids.get("nasa-early-universe") else None

        event_sources = []
        def add(source_key: str, **kwargs):
            source_id = ids.get(source_key)
            if not source_id:
                return
            event_sources.append(_record_event(engine, source_id=source_id, **kwargs))

        if cosmic_frame and ids.get("nasa-universe-overview"):
            add("nasa-universe-overview", title="Cosmic inflation (NASA current-theory chronology)",
                description="NASA presents cosmic inflation as occurring around 13.8 billion years ago and explicitly says what preceded it or powered it is not known.",
                domain="cosmology", frame_id=bp_frame["id"], start="13800000000", end="13800000000",
                precision="Approximate source wording; numerical uncertainty not supplied.", assertion_kind="theory",
                source_locator="The Universe's History > Cosmic Inflation", event_time="Around 13.8 billion years before present.",
                related_terms=["cosmic inflation", "universe"])
            add("nasa-universe-overview", title="Big Bang and nucleosynthesis (frame origin)",
                description="NASA describes energy transfer from inflation to matter and light and the subsequent hot early-universe state; the Big Bang origin here is the frame convention.",
                domain="cosmology", frame_id=cosmic_frame["id"], start="0", end="0", precision="Frame origin, not an independently measured instant.",
                assertion_kind="theory", source_locator="The Universe's History > Big Bang and Nucleosynthesis", event_time="Frame origin.",
                related_terms=["big bang", "nucleosynthesis"])
        if seconds_frame and ids.get("nasa-universe-overview"):
            add("nasa-universe-overview", title="Primordial nucleosynthesis and early elements", description="NASA states that protons and neutrons produced hydrogen, helium and traces of lithium and beryllium in the minutes following the Big Bang; it says most present-day helium had formed after five minutes.",
                domain="cosmology", frame_id=seconds_frame["id"], start="0", end="300", precision="Coarse source-bounded first-five-minute interval; source supplies no formal uncertainty.",
                record_type="world_period", assertion_kind="historical_description", source_locator="The Universe's History > Big Bang and Nucleosynthesis",
                event_time="Following minutes after the Big Bang; most present-day helium after five minutes.", related_terms=["hydrogen", "helium", "nucleosynthesis"])
        if cosmic_frame and ids.get("nasa-universe-overview"):
            add("nasa-universe-overview", title="Recombination and release of the cosmic microwave background", description="NASA places recombination around 380,000 years after the Big Bang, when the universe became transparent and the cosmic microwave background light could travel freely.",
                domain="cosmology", frame_id=cosmic_frame["id"], start="380000", end="380000", precision="Approximate source value; numerical uncertainty not supplied.",
                assertion_kind="historical_description", source_locator="The Universe's History > Recombination", event_time="Around 380,000 years after the Big Bang.",
                related_terms=["recombination", "cosmic microwave background", "CMB"])
            add("nasa-universe-overview", title="Dark Ages of the universe", description="NASA describes an opaque interval after the cosmic microwave background during which the universe remained dark for the next 200 million years; no numerical onset age is asserted here.",
                domain="cosmology", frame_id=cosmic_frame["id"], start=None, end=None, precision="Relative duration only; no numeric onset or endpoint normalized.",
                status="asserted_in_source", record_type="world_period", assertion_kind="historical_description",
                source_locator="The Universe's History > Dark Ages", event_time="After the cosmic microwave background; for the next 200 million years.",
                related_terms=["dark ages", "cosmic microwave background"])
        if cosmic_frame and ids.get("nasa-early-universe"):
            add("nasa-early-universe", title="Cosmic Dawn (approximate period)", description="NASA Webb describes Cosmic Dawn as approximately 50 million to one billion years after the Big Bang, when the first stars and galaxies formed.",
                domain="astronomy", frame_id=cosmic_frame["id"], start="50000000", end="1000000000", precision="Both endpoints approximate; numeric uncertainty not supplied.",
                status="asserted_in_source", record_type="world_period", assertion_kind="historical_description",
                source_locator="Early Universe > Webb Science Theme", event_time="Approximately 50 million to one billion years after the Big Bang.",
                related_terms=["first stars", "first galaxies", "cosmic dawn"])
        if cosmic_frame and ce_frame and ids.get("nasa-early-universe"):
            add("nasa-early-universe", title="MoM-z14 confirmed as a very early galaxy observation", description="NASA's Webb page states that MoM-z14 was confirmed in June 2025 at redshift z=14.44 and existed about 280 million years after the Big Bang.",
                domain="astronomy", frame_id=cosmic_frame["id"], start="280000000", end="280000000", precision="Approximate cosmic age; no numerical uncertainty supplied.",
                assertion_kind="observation", source_locator="Early Universe > Finding galaxies further away than ever before seen",
                event_time="Galaxy epoch about 280 million years after the Big Bang.",
                confirmation_or_revision_time={"frame_id": ce_frame["id"], "start":"2025", "end":"2025", "precision":"Year interval; source specifies June 2025.", "source_ids":[ids["nasa-early-universe"]]},
                related_terms=["MoM-z14", "galaxy", "redshift"])
            add("nasa-early-universe", title="Firefly Sparkle galaxy star clusters", description="NASA Webb reports distinct star clusters in the Firefly Sparkle galaxy at a cosmic age of about 600 million years after the Big Bang.",
                domain="astronomy", frame_id=cosmic_frame["id"], start="600000000", end="600000000", precision="Approximate cosmic age; no numerical uncertainty supplied.",
                assertion_kind="observation", source_locator="Early Universe > Star clusters which existed 600 million years after the big bang",
                event_time="About 600 million years after the Big Bang.", related_terms=["Firefly Sparkle", "star cluster", "galaxy"])
            add("nasa-early-universe", title="Earliest supernova confirmed by Webb (reported source claim)", description="NASA's Webb page reports a supernova when the universe was about 730 million years old and a linked observation chain following a gamma-ray burst in mid-March 2026; these are kept as distinct event and observation times.",
                domain="astronomy", frame_id=cosmic_frame["id"], start="730000000", end="730000000", precision="Approximate cosmic age; source says about 730 million years.",
                assertion_kind="observation", source_locator="Early Universe > Confirmed earliest supernova to date",
                event_time="Supernova at cosmic age about 730 million years.",
                observation_time={"frame_id": ce_frame["id"], "start":"2026", "end":"2026", "precision":"Year interval; source describes the triggering gamma-ray burst as mid-March 2026.", "source_ids":[ids["nasa-early-universe"]]},
                related_terms=["supernova", "gamma-ray burst", "Webb"])
        if bp_frame and ids.get("usgs-geologic-time-introduction"):
            add("usgs-geologic-time-introduction", title="Earth age in the USGS geologic-time introduction", description="The USGS educational introduction gives the age of Earth as about 4.6 billion years; this remains a source-attributed approximate value.",
                domain="earth_sciences", frame_id=bp_frame["id"], start="4600000000", end="4600000000", precision="Approximate source value; numerical uncertainty not supplied.",
                assertion_kind="historical_description", source_locator="USGS Introduction > geologic time and the age of Earth",
                event_time="About 4.6 billion years before present.", related_terms=["Earth", "geologic time"])
        if bp_frame and ids.get("nasa-solar-system-formation"):
            add("nasa-solar-system-formation", title="Solar system formation (NASA approximate chronology)",
                description="NASA states that the solar system formed about 4.6 billion years ago from a dense interstellar gas-and-dust cloud that collapsed into a solar nebula; this is source-attributed and approximate.",
                domain="astronomy", frame_id=bp_frame["id"], start="4600000000", end="4600000000",
                precision="About 4.6 billion years; no numerical uncertainty specified on this page.",
                assertion_kind="historical_description", source_locator="Solar System Facts > Formation",
                event_time="About 4.6 billion years before present.", related_terms=["solar system", "Sun", "planet"])
        if bp_frame and ids.get("usgs-pangaea-history"):
            add("usgs-pangaea-history", title="Pangaea breakup begins (USGS historical account)",
                description="USGS describes Pangaea as beginning to break up about 225–200 million years ago; this broad interval is retained as stated, without inferring a single boundary date or causation beyond the source account.",
                domain="earth_sciences", frame_id=bp_frame["id"], start="225000000", end="200000000",
                precision="Approximate source interval, 225–200 million years before present.",
                assertion_kind="historical_description", record_type="world_period",
                source_locator="This Dynamic Earth > Historical perspective",
                event_time="About 225–200 million years before present.", related_terms=["Pangaea", "continental drift", "continents"])
        if bp_frame and ids.get("plos-stromatolite-review"):
            add("plos-stromatolite-review", title="Geological record of microbialites (source-attributed chronology)",
                description="The PLOS ONE article states that geological records indicate microbialites first appeared about 3.5 billion years ago and were the main evidence of life for the next two billion years. This is retained as the article's attributed account, not an independently adjudicated origin-of-life date.",
                domain="biology_and_earth_sciences", frame_id=bp_frame["id"], start="3500000000", end="3500000000",
                precision="About 3.5 Ga as stated in the article; no numeric uncertainty given.", assertion_kind="historical_description",
                source_locator="Introduction, paragraph beginning 'Geological records indicate that microbialites first appeared'",
                event_time="Geological record places microbialites at about 3.5 Ga.", related_terms=["microbialite", "stromatolite", "cyanobacteria", "life"])
            add("plos-stromatolite-review", title="Reported stromatolite decline interval", description="The article links a decline in stromatolite abundance and diversity to the interval about 1.0–0.7 billion years ago and notes proposed biological explanations; retain the interval and source attribution without treating the proposed mechanism as established causation.",
                domain="biology_and_earth_sciences", frame_id=bp_frame["id"], start="1000000000", end="700000000",
                precision="Approximate interval as stated in article; no numeric uncertainty given.", record_type="world_period",
                assertion_kind="historical_description", source_locator="Introduction, paragraph on stromatolite decline",
                event_time="About 1.0–0.7 Ga before present.", related_terms=["stromatolite", "metazoan", "microbialite"])

        run_state["events"] = [{"id": item["id"], "title": item["title"], "record_type": item["record_type"],
            "domain": item["domain"], "source_ids": item["source_ids"], "related_record_ids": item.get("related_record_ids", []),
            "temporal": item["temporal"], "epistemic_status": item["epistemic_status"]} for item in event_sources]
        run_state["frame_ids"] = {key: value["id"] if value else "" for key, value in {
            "cosmic_age_years": cosmic_frame, "elapsed_seconds_after_big_bang": seconds_frame,
            "years_before_present": bp_frame, "calendar_year_ce": ce_frame,
        }.items()}
        exercise = {}
        if run_state.get("timeline_import", {}).get("frame_id"):
            chart_frame_id = run_state["timeline_import"]["frame_id"]
            exercise["recent_geologic_periods"] = engine.registry.invoke("timeline.search", context,
                {"frame_id": chart_frame_id, "start": "0", "end": "5", "limit": 1000})
            chart_rows = engine.store.db.execute("SELECT payload FROM nodes WHERE kind='world_period'").fetchall()
            by_code = {json.loads(row[0]).get("chart_code"): json.loads(row[0]) for row in chart_rows
                       if json.loads(row[0]).get("chart_version") == "2026-06"}
            if by_code.get("Aalenian") and by_code.get("Albian"):
                pair = {"left_id": by_code["Aalenian"]["id"], "right_id": by_code["Albian"]["id"]}
                exercise["geologic_period_comparison"] = engine.registry.invoke("timeline.compare", context, pair)
                exercise["geologic_period_relation"] = engine.registry.invoke("timeline.relate", context, pair)
            else:
                exercise["geologic_period_comparison"] = {"status": "MISSING_SOURCE_UNITS"}
        if cosmic_frame and len(event_sources) >= 2:
            cosmic_ids = [item["id"] for item in event_sources if item.get("temporal", {}).get("frame_id") == cosmic_frame["id"]]
            if len(cosmic_ids) >= 2:
                exercise["approximate_cosmic_event_comparison"] = engine.registry.invoke("timeline.compare", context,
                    {"left_id": cosmic_ids[0], "right_id": cosmic_ids[1]})
            exercise["cosmic_age_search"] = engine.registry.invoke("timeline.search", context,
                {"frame_id": cosmic_frame["id"], "start": "0", "end": "1000000000", "limit": 1000})
        run_state["timeline_exercise"] = exercise
        run_state["status"] = "CONSTRUCTION_IN_PROGRESS"
        run_state["raw_source_persisted"] = False
        run_state["database"] = str(DB.relative_to(ROOT))
        for item in queue.get("items", []):
            if item.get("id") == "cosmology-deep-time":
                item["acquired_event_count"] = sum(1 for event in event_sources if event.get("domain") in {"cosmology", "astronomy"})
                item["status"] = "ACQUIRED_PARTIAL" if item.get("acquired_event_count") else item.get("status", "QUEUED")
                item["next_action"] = "Continue astronomy and cosmology acquisitions across sources and chronology scales; reconcile later observations and disagreements."
            elif item.get("id") == "earth-geologic-time":
                item["chronostratigraphic_import"] = run_state.get("timeline_import", {})
                item["acquired_event_count"] = sum(1 for event in event_sources if event.get("domain") == "earth_sciences")
                item["status"] = "ACQUIRED_PARTIAL" if run_state.get("timeline_import", {}).get("period_count") or item.get("acquired_event_count") else item.get("status", "QUEUED")
                item["next_action"] = "Extend the versioned time scale with sourced Earth-system, climate and biological events; retain uncertainty and chart revisions."
            elif item.get("id") == "chronology-interfaces-and-navigation":
                item["capabilities"] = ["timeline.frame.create", "timeline.event.record", "timeline.compare", "timeline.relate", "timeline.search", "timeline.import_ics_chart"]
                item["status"] = "IMPLEMENTED_PARTIAL"
                item["next_action"] = "Connect imported and acquired timeline records to existing knowledge consumers and time-aware world queries."
        construction_counts = {
            "chronostratigraphic_units": run_state.get("timeline_import", {}).get("period_count", 0),
            "stratigraphic_hierarchy_relations": run_state.get("timeline_import", {}).get("hierarchy_relation_count", 0),
            "sourced_world_events_and_periods": len(event_sources),
            "canonical_sources_acquired_or_reused": sum(1 for value in run_state["sources"].values() if value.get("status") in {"ACQUIRED", "REUSED"}) + (1 if run_state.get("timeline_import", {}).get("source_id") else 0),
            "cosmic_search_results": exercise.get("cosmic_age_search", {}).get("count", 0),
            "recent_geologic_search_results": exercise.get("recent_geologic_periods", {}).get("count", 0),
            "timeline_relation_status": exercise.get("geologic_period_relation", {}).get("predicate", "NOT_PERSISTED"),
        }
        run_state["construction_counts"] = construction_counts
        for item in queue.get("items", []):
            if item.get("id") == "cosmology-deep-time":
                item["status"] = "ACQUIRED_AND_EXERCISED_PARTIAL" if construction_counts["sourced_world_events_and_periods"] else item.get("status", "QUEUED")
            elif item.get("id") == "earth-geologic-time":
                item["status"] = "ACQUIRED_AND_EXERCISED_PARTIAL" if construction_counts["chronostratigraphic_units"] else item.get("status", "QUEUED")
            elif item.get("id") == "chronology-interfaces-and-navigation":
                item["functional_exercise"] = exercise
                item["status"] = "EXERCISED_PARTIAL" if exercise else item.get("status", "IMPLEMENTED_PARTIAL")
        _save_queue(queue)
        return {"status": run_state["status"], "timeline_import": run_state["timeline_import"],
                "sources": run_state["sources"], "events_added_or_reused": len(event_sources),
                "event_ids": [item["id"] for item in event_sources]}
    finally:
        engine.close()


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
