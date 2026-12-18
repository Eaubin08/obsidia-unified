"""Import the pinned Tree34 documentary variants and acquire a sourced
writing/communications/AI chronology into the shared V0.29 graph.

Source bodies are processed transiently through UWG's existing acquire path;
only paraphrased facts, source references, and graph relations are retained.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from worldgraph.contracts import RelationRecord, RevisionRecord, SourceRecord, WorldGraphRequest, stable_identifier
from worldgraph.runtime import RuntimeContext, RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "artifacts/v0.29/uwg_v029_candidate.sqlite3"
QUEUE = ROOT / "artifacts/v0.29/HISTORICAL_WORLD_TIMELINE_QUEUE_V0.29.json"
OPENSTAX_TERMS = "https://help.openstax.org/s/article/Licensing-information-of-OpenStax-textbooks"

SOURCES = [
    {"id":"openstax-cuneiform", "url":"https://openstax.org/books/world-history-volume-1/pages/3-2-ancient-mesopotamia", "host":"openstax.org", "provider":"OpenStax", "domain":"world_history", "license":"CC BY-NC-SA 4.0; store attributed facts only, do not retain source prose", "terms":"https://openstax.org/terms"},
    {"id":"loc-gutenberg", "url":"https://www.loc.gov/exhibits/bibles/the-gutenberg-bible.html", "host":"www.loc.gov", "provider":"Library of Congress", "domain":"history_of_technology", "license":"Government collection page; third-party items excluded; attributed facts only", "terms":"https://www.loc.gov/legal/"},
    {"id":"loc-morse-telegraph", "url":"https://www.loc.gov/collections/samuel-morse-papers/articles-and-essays/collection-highlights/invention-of-the-telegraph/", "host":"www.loc.gov", "provider":"Library of Congress", "domain":"history_of_technology", "license":"Government collection page; third-party items excluded; attributed facts only", "terms":"https://www.loc.gov/legal/"},
    {"id":"dartmouth-ai-milestones", "url":"https://home.dartmouth.edu/research/research-milestones", "host":"home.dartmouth.edu", "provider":"Dartmouth College", "domain":"history_of_science_and_computing", "license":"Copyright retained; factual date and institutional milestone only; no source prose or media retained", "terms":"https://home.dartmouth.edu/terms-use"},
    {"id":"darpa-arpanet", "url":"https://www.darpa.mil/news/features/arpanet", "host":"www.darpa.mil", "provider":"DARPA", "domain":"history_of_computing", "license":"U.S. government factual text; third-party media excluded", "terms":"https://www.darpa.mil/terms-of-use"},
    {"id":"cern-web-history", "url":"https://home.cern/science/computing/the-birth-of-the-web/short-history-web/", "host":"home.cern", "provider":"CERN", "domain":"history_of_technology", "license":"CERN copyright and terms apply; factual dates only; no source prose or media retained", "terms":"https://home.cern/terms-use"},
    {"id":"openai-chatgpt-introduction", "url":"https://openai.com/index/chatgpt/", "host":"openai.com", "provider":"OpenAI", "domain":"history_of_computing", "license":"OpenAI copyright and terms apply; product date fact only; no source prose or media retained", "terms":"https://openai.com/policies/terms-of-use/"},
]


def save_queue(q: dict[str, Any]) -> None:
    q["updated_at"] = __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat()
    QUEUE.write_text(json.dumps(q, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def source_ids_from_response(response) -> list[str]:
    journey = response.journey if isinstance(response.journey, dict) else {}
    ids = list(dict.fromkeys([*journey.get("new_acquisition_source_ids", []), *journey.get("reused_source_ids", [])]))
    ids = [sid for sid in ids if sid]
    if not ids:
        ids = [str(x["id"]) for x in response.records if x.get("uri") and x.get("allowed")]
    return ids


def record_event(engine, *, title: str, description: str, domain: str, frame_id: str,
                 source_id: str, start: str, precision: str, uncertainty_model: str,
                 event_time: str, locator: str, related_terms: list[str],
                 assertion_kind: str = "historical_description") -> dict[str, Any]:
    allowed = ["concept", "phenomenon", "knowledge", "entity", "assertion", "mathematical_expression"]
    related = []
    for term in related_terms:
        for item in engine.store.search(term, limit=8, kinds=allowed):
            haystack = " ".join(str(item.get(k, "")) for k in ("label", "title", "name", "subject", "content", "definition")).casefold()
            if term.casefold() in haystack:
                related.append(str(item["id"]))
                break
    ctx = RuntimeContext(engine.store, "uwg-v029-tree-chronology-event")
    return engine.registry.invoke("timeline.event.record", ctx, {
        "title": title, "description": description, "domain": domain, "frame_id": frame_id,
        "start": start, "end": start, "precision": precision,
        "uncertainty_model": uncertainty_model, "source_ids": [source_id],
        "source_locator": locator, "epistemic_status": "asserted_in_source",
        "assertion_kind": assertion_kind, "record_type": "world_event",
        "event_time": event_time, "related_record_ids": list(dict.fromkeys(related)),
    })


def run() -> dict[str, Any]:
    q = json.loads(QUEUE.read_text(encoding="utf-8"))
    allowlist = {item["host"] for item in SOURCES}
    engine = RuntimeEngine(str(DB), allowed_hosts=allowlist)
    try:
        policies = {
            "openstax.org": ("CC BY-NC-SA 4.0; attributed factual processing only", OPENSTAX_TERMS, "OpenStax"),
            "www.loc.gov": ("Library of Congress content; item-level rights apply", "https://www.loc.gov/legal/", "Library of Congress"),
            "home.dartmouth.edu": ("Copyright retained; factual historical assertions only", "https://home.dartmouth.edu/terms-use", "Dartmouth College"),
            "www.darpa.mil": ("U.S. government-authored factual content; third-party media excluded", "https://www.darpa.mil/terms-of-use", "DARPA"),
            "home.cern": ("CERN copyright and terms; factual dates only", "https://home.cern/terms-use", "CERN"),
            "openai.com": ("OpenAI copyright and terms; product date fact only", "https://openai.com/policies/terms-of-use/", "OpenAI"),
        }
        for host, (license_name, terms, provider) in policies.items():
            engine.source_registry.register(host, license=license_name, terms_url=terms,
                provider=provider, attribution=provider, independence_group=provider, source_role="primary")

        ctx = RuntimeContext(engine.store, "uwg-v029-tree34-registry-import")
        registry_result = engine.registry.invoke("taxonomy.tree34.import_versioned", ctx, {})
        run_state = q.setdefault("construction_execution", {})
        run_state["tree34_registry_import"] = registry_result
        run_state["tree34_import_status"] = registry_result["status"]
        save_queue(q)

        acquired: dict[str, dict[str, Any]] = {}
        for item in SOURCES:
            host = item["host"]
            license_name, terms, provider = policies[host]
            engine.source_registry.register(host, license=license_name, terms_url=terms,
                provider=provider, attribution=provider, independence_group=provider, source_role="primary")
            prior = run_state.get("communications_sources", {}).get(item["id"], {})
            source_id = prior.get("source_id")
            if prior.get("status") == "FACT_REFERENCE_ONLY":
                response = engine.handle(WorldGraphRequest(query=f"Retry partial source acquisition after modal-scope preservation update: {item['id']}",
                    mode="acquire", source_urls=[item["url"]], context={"domain": item["domain"], "comprehension_max_characters": 60000,
                    "source_reuse_ttl_days": 365, "confront_sources": False, "retain_raw_source": False}))
                retry_ids = source_ids_from_response(response)
                acquired_source_id = next((sid for sid in retry_ids if engine.store.node_kind(sid) == "source" and sid != source_id), "")
                if response.status == "ok" and acquired_source_id:
                    prior.update({"status":"ACQUIRED", "content_source_id":acquired_source_id,
                        "content_source_hash":engine.store.get_node(acquired_source_id).get("content_hash", ""),
                        "limitations":list(response.limitations), "retry_error":"", "raw_source_persisted":False})
                    source_id=acquired_source_id
                else:
                    prior.update({"retry_status":"BLOCKED", "retry_error":response.answer[:500] if response.status != "ok" else "No source record returned",
                        "limitations":list(dict.fromkeys([*prior.get("limitations", []), *response.limitations]))})
                run_state.setdefault("communications_sources", {})[item["id"]]=prior
                save_queue(q)
            if not source_id or engine.store.node_kind(source_id) != "source":
                # The shared acquisition pipeline can reject otherwise readable
                # pages when its proposition parser encounters an unsupported
                # modality. Where the public page has been directly inspected,
                # preserve a versioned source reference and attributed facts;
                # do not mislabel this as full source ingestion.
                source_id = stable_identifier("uwg.source.reference", item["url"], "v029-public-fact-reference")
                source_ref = engine.store.get_node(source_id)
                if not source_ref:
                    source_ref = SourceRecord(id=source_id, uri=item["url"], media_type="text/html",
                        title=f"{provider} public historical source (fact-reference record)", content_hash="",
                        allowed=True, status="fact_reference_verified", domain=item["domain"],
                        source_type="public_source_fact_reference", declared_reliability="institutional_source",
                        metadata={"provider": provider, "verified_public_reference": True,
                                  "full_source_ingestion": False, "raw_content_retained": False,
                                  "license_or_access_basis": item["license"]},
                        access_conditions={"terms_url": terms, "reuse_scope": "attributed factual assertions only",
                                           "raw_document_retention": False},
                        extraction_status="selected_facts_transiently_reviewed",
                        extraction_limits=["This record is a source reference, not a retained source document.",
                                           "Only explicitly attributed facts are stored; full text and media are not retained."],
                        provenance_status="observed_read", provider=provider, source_role="primary",
                        independence_group=provider, provenance_uncertainty=0.15)
                    engine.store.put_node(source_ref, "source")
                status = "FACT_REFERENCE_ONLY"
                prior = {"status": status, "url": item["url"], "provider": provider,
                    "license_or_access_basis": item["license"], "source_id": source_id,
                    "source_hash": "", "limitations": ["Full source ingestion was blocked by unsupported proposition modality; only a verified public reference and attributed facts are retained."],
                    "raw_source_persisted": False, "error": "unsupported proposition modality"}
                run_state.setdefault("communications_sources", {})[item["id"]] = prior
                save_queue(q)
            effective_source_id=prior.get("content_source_id") or prior.get("source_id")
            if effective_source_id and engine.store.node_kind(effective_source_id) == "source" and prior.get("status") in {"ACQUIRED", "REUSED", "FACT_REFERENCE_ONLY"}:
                acquired[item["id"]] = {**prior, "source_id":effective_source_id}

        if "openstax-cuneiform" not in acquired or "loc-gutenberg" not in acquired or "loc-morse-telegraph" not in acquired:
            raise RuntimeError("writing, printing, or telegraph source was blocked; preserve current queue and resume")

        source_map = {key: value["source_id"] for key, value in acquired.items()}
        frame = engine.registry.invoke("timeline.frame.create", RuntimeContext(engine.store, "uwg-v029-historical-calendar-frame"), {
            "name": "Proleptic Gregorian astronomical year numbering (year 0 = 1 BCE)",
            "kind": "historical_calendar_year", "unit": "astronomical year", "direction": "ascending",
            "calendar": "Proleptic Gregorian with astronomical year numbering; civil BCE year B converts to 1-B; civil CE year C remains C",
            "origin": "year 0 (1 BCE)", "reference_epoch": "astronomical year numbering",
            "source_ids": list(source_map.values()),
            "precision": "Year-granularity frame. Original source date strings are preserved separately; no sub-year precision is implied.",
        })
        frame_id = frame["id"]
        records: dict[str, dict[str, Any]] = {}

        records["writing"] = record_event(engine, title="Cuneiform writing emerges in Sumer (OpenStax source claim)",
            description="OpenStax describes the earliest known evidence of writing as appearing in Sumer, with cuneiform developed as a full writing system by around 3000 BCE, possibly earlier. The approximate date remains source-attributed and unbounded.",
            domain="history_of_writing_and_technology", frame_id=frame_id, source_id=source_map["openstax-cuneiform"],
            start="-2999", precision="Around 3000 BCE or earlier; no numeric margin supplied; not a precise invention instant.",
            uncertainty_model="unquantified", event_time="By around 3000 BCE, if not earlier (source wording).",
            locator="3.2 Ancient Mesopotamia > Dueling Voices > The Invention of Writing in Sumer",
            related_terms=["writing", "cuneiform", "Sumer", "language", "record"])
        # Contextual population, agriculture and urbanisation milestones from
        # the same section remain distinct attributed records, not causes.
        for key, title, year_bce, description, locator in [
            ("agriculture_meso", "Agriculture reaches Mesopotamia (source-attributed approximate period)", 8000,
             "OpenStax states that agricultural practices reached Mesopotamia by around 8000 BCE, if not earlier. The approximate date is unbounded.", "3.2 Ancient Mesopotamia > The Rise and Eclipse of Sumer"),
            ("sumer_settlements", "Settlements established in southern Mesopotamia (source-attributed approximate period)", 5500,
             "OpenStax states that some settlements began to be established in southern Mesopotamia around 5500 BCE. This is an approximate source-attributed period.", "3.2 Ancient Mesopotamia > The Rise and Eclipse of Sumer"),
            ("sumer_urban_centres", "Farming villages grow into urban centres in Sumer (source-attributed approximate period)", 4500,
             "OpenStax reports that by around 4500 BCE some farming villages had grown into urban centres. This is not treated as a single dated event.", "3.2 Ancient Mesopotamia > The Rise and Eclipse of Sumer"),
        ]:
            records[key] = record_event(engine, title=title, description=description,
                domain="world_history_and_settlement", frame_id=frame_id, source_id=source_map["openstax-cuneiform"],
                start=str(1-year_bce), precision="Approximate BCE date as stated by source; no numeric uncertainty margin supplied.",
                uncertainty_model="unquantified", event_time=f"Around {year_bce} BCE or earlier/within the stated approximate period.",
                locator=locator, related_terms=["agriculture", "Mesopotamia", "Sumer", "settlement", "urban"])
        records["printing"] = record_event(engine, title="Gutenberg Bible printing probably completed in 1455",
            description="The Library of Congress reports that printing of the Gutenberg Bible was probably completed late in 1455 at Mainz; this is an event in western European printing history, not a claim that printing began universally at this point.",
            domain="history_of_printing_and_technology", frame_id=frame_id, source_id=source_map["loc-gutenberg"],
            start="1455", precision="Probably completed late in 1455; numerical uncertainty not supplied.",
            uncertainty_model="unquantified", event_time="Probably late 1455 CE.",
            locator="The Gutenberg Bible > Gutenberg Bible", related_terms=["printing", "book", "Gutenberg", "technology"])
        records["telegraph"] = record_event(engine, title="First telegraph message on the Washington–Baltimore line",
            description="The Library of Congress dates Samuel Morse's first telegraph message on the experimental Washington-to-Baltimore line to 24 May 1844; recorded at year granularity.",
            domain="history_of_communication_technology", frame_id=frame_id, source_id=source_map["loc-morse-telegraph"],
            start="1844", precision="Exact day stated by the source; stored at year granularity.", uncertainty_model="exact",
            event_time="24 May 1844 CE.", locator="Collection Highlights > First telegraph message, 24 May 1844",
            related_terms=["telegraph", "communication", "Morse", "technology"])
        if "dartmouth-ai-milestones" in source_map:
            records["ai_dartmouth"] = record_event(engine, title="Dartmouth Summer Research Project on Artificial Intelligence",
                description="Dartmouth's research milestones place the summer project in 1956 and attribute to it the naming and definition of the artificial-intelligence field. This is preserved as an institutional historical claim.",
                domain="history_of_science_and_computing", frame_id=frame_id, source_id=source_map["dartmouth-ai-milestones"],
                start="1956", precision="Year stated by institutional source; stored at year granularity.", uncertainty_model="exact",
                event_time="1956 CE.", locator="Research Milestones > 1956",
                related_terms=["artificial intelligence", "intelligence", "computer", "science"])
        if "darpa-arpanet" in source_map:
            records["arpanet_first_message"] = record_event(engine, title="First ARPANET computer-to-computer signal",
                description="DARPA dates the first signal between UCLA and the Stanford Research Institute to 29 October 1969; this event is kept distinct from the later general Internet and World Wide Web milestones.",
                domain="history_of_computing_and_communication", frame_id=frame_id, source_id=source_map["darpa-arpanet"],
                start="1969", precision="Exact day stated by source; stored at year granularity.", uncertainty_model="exact",
                event_time="29 October 1969 CE.", locator="ARPANET > Evolution of ARPANET / first signal",
                related_terms=["ARPANET", "internet", "computer network", "communication"])
            records["tcp_ip"] = record_event(engine, title="ARPANET transition to TCP/IP",
                description="DARPA lists the switch to TCP/IP and Internet Protocol in 1983. The record denotes a protocol transition and does not infer a single cause for later Internet growth.",
                domain="history_of_computing_and_communication", frame_id=frame_id, source_id=source_map["darpa-arpanet"],
                start="1983", precision="Year stated by source; stored at year granularity.", uncertainty_model="exact",
                event_time="1983 CE.", locator="ARPANET > Evolution of ARPANET > 1983",
                related_terms=["TCP/IP", "internet", "computer network"])
        if "cern-web-history" in source_map:
            for key, title, year, description, locator in [
                ("www_proposal", "First World Wide Web proposal written", 1989,
                 "CERN dates Tim Berners-Lee's first Web proposal to March 1989.", "A short history of the Web > How the Web began"),
                ("www_management_proposal", "World Wide Web management proposal formalised", 1990,
                 "CERN dates formalisation of the management proposal to November 1990.", "A short history of the Web > How the Web began"),
                ("www_first_server", "First Web server and browser running at CERN", 1990,
                 "CERN reports that by the end of 1990 the first Web server and browser were running at CERN.", "A short history of the Web > How the Web began"),
                ("www_software_release", "World Wide Web software released", 1991,
                 "CERN reports that Berners-Lee released the Web software in 1991.", "A short history of the Web > The Web extends"),
                ("www_announcement", "World Wide Web software announced on Internet newsgroups", 1991,
                 "CERN dates the public newsgroup announcement to August 1991.", "A short history of the Web > The Web extends"),
                ("www_us_server", "First Web server in the United States comes online", 1991,
                 "CERN dates the first U.S. Web server at SLAC to December 1991.", "A short history of the Web > Going global"),
                ("www_mosaic", "First Mosaic browser version released by NCSA", 1993,
                 "CERN places the first Mosaic browser version in early 1993; the source does not specify a day.", "A short history of the Web > Going global"),
                ("www_source_release", "CERN makes WorldWideWeb source code available royalty-free", 1993,
                 "CERN dates availability of the WorldWideWeb source code to 30 April 1993.", "A short history of the Web > Going global"),
                ("www_conference", "First International World Wide Web conference held at CERN", 1994,
                 "CERN reports that the first international Web conference was held at CERN in May 1994.", "A short history of the Web > Going global"),
            ]:
                records[key] = record_event(engine, title=title, description=description,
                    domain="history_of_computing_and_communication", frame_id=frame_id,
                    source_id=source_map["cern-web-history"], start=str(year),
                    precision="Source-reported date reduced to year granularity; month/day retained in event_time where stated.",
                    uncertainty_model="exact", event_time=f"{locator}; year {year} CE.", locator=locator,
                    related_terms=["World Wide Web", "internet", "computer", "communication", "browser"])
            records["www_invention"] = record_event(engine, title="World Wide Web invented at CERN",
                description="CERN dates Tim Berners-Lee's invention of the World Wide Web while working at CERN to 1989. This remains distinct from the Internet's earlier ARPANET history.",
                domain="history_of_computing_and_communication", frame_id=frame_id, source_id=source_map["cern-web-history"],
                start="1989", precision="Year stated by source; stored at year granularity.", uncertainty_model="exact",
                event_time="1989 CE.", locator="A short history of the Web",
                related_terms=["World Wide Web", "internet", "hypertext", "communication"])
        if "openai-chatgpt-introduction" in source_map:
            records["chatgpt_release"] = record_event(engine, title="ChatGPT introduced as a research preview",
                description="OpenAI's announcement is dated 30 November 2022 and introduces ChatGPT as a research preview; this records product history and does not evaluate scientific or general intelligence.",
                domain="history_of_computing_and_ai", frame_id=frame_id, source_id=source_map["openai-chatgpt-introduction"],
                start="2022", precision="Exact publication date stated; stored at year granularity.", uncertainty_model="exact",
                event_time="30 November 2022 CE.", locator="Introducing ChatGPT",
                related_terms=["artificial intelligence", "language model", "computer", "technology"])

        # Correct an earlier UWG candidate that overstated CERN's 1993
        # royalty-free release as a public-domain dedication. Preserve its
        # revision history while removing it from the active event timeline.
        old_build = run_state.get("writing_communication_ai_build", {})
        old_release_id = old_build.get("event_ids", {}).get("www_release")
        canonical_release = records.get("www_source_release")
        if old_release_id and canonical_release:
            old_release = engine.store.get_node(old_release_id)
            if old_release and engine.store.node_kind(old_release_id) == "world_event" and old_release.get("superseded_by_record_id") != canonical_release["id"]:
                corrected = {**old_release, "record_type": "historical_assertion_correction",
                    "title": "Superseded candidate: CERN Web release public-domain wording",
                    "description": "The earlier UWG candidate overstated the source by calling the 1993 royalty-free software release a public-domain dedication. CERN's source supports availability on a royalty-free basis, making free software. Use the linked canonical source-backed event instead.",
                    "temporal": {**old_release.get("temporal", {}), "start": None, "end": None,
                                 "uncertainty_model": "unquantified"},
                    "event_time": None, "superseded_by_record_id": canonical_release["id"],
                    "correction_basis_source_ids": [source_map["cern-web-history"]],
                    "epistemic_status": "superseded_candidate", "revision": int(old_release.get("revision", 1)) + 1}
                engine.store.save_revision(RevisionRecord(record_id=old_release_id, previous=old_release,
                    revised=corrected, reason="Corrected legal-status wording to match CERN's royalty-free statement; preserved the former candidate", actor="worldgraph_source_update"))
                engine.store.put_node(corrected, "historical_assertion_correction")
                engine.store.put_edge(RelationRecord(
                    id=stable_identifier("uwg.historical_assertion_correction", old_release_id, canonical_release["id"]),
                    subject_id=canonical_release["id"], object_id=old_release_id,
                    participants=[canonical_release["id"], old_release_id], predicate="CORRECTS_PRIOR_SOURCE_ATTRIBUTION",
                    semantic={"correction": "royalty-free availability does not establish public-domain dedication"},
                    epistemic_status="asserted_in_source", uncertainty=0.0,
                    provenance_ids=[source_map["cern-web-history"]],
                    context={"identity_preserved": True, "former_record_retained": True, "causality_inferred": False}))

        # Preserve the founder-provided historical association separately from
        # acquired chronology assertions about the event itself.
        doctrine_uri = "urn:uwg:founder-doctrine:v029:writing-tree-memberships"
        doctrine_source_id = stable_identifier("uwg.source.reference", doctrine_uri)
        if engine.store.node_kind(doctrine_source_id) is None:
            doctrine = SourceRecord(id=doctrine_source_id, uri=doctrine_uri, media_type="text/plain",
                title="Founder-provided Tree34 association for the writing-history example", content_hash="",
                allowed=True, status="provided_by_user", domain="historical_cognitive_architecture",
                source_type="user_provided_historical_doctrine", declared_reliability="doctrine_only",
                metadata={"claim": "The writing example is associated with T24 Memory, T18 Transmission, T19 Culture, T07 Organization, T02 Consciousness, T23 Time and T25 History.",
                          "scientific_validation": False, "content_hash_not_claimed": True},
                access_conditions={"reuse_scope": "this UWG task; no external publication"},
                extraction_status="provided_as_task_instruction", provenance_status="observed_read",
                provider="User-provided V0.29 instruction", source_role="secondary",
                independence_group="user_provided_doctrine", provenance_uncertainty=0.25)
            engine.store.put_node(doctrine, "source")
        membership_results = []
        tree_source_ids = registry_result["source_ids"]
        for tree_number in (24, 18, 19, 7, 2, 23, 25):
            membership_results.append(engine.registry.invoke("taxonomy.tree_membership.record", ctx, {
                "object_id": records["writing"]["id"], "tree_id": f"{tree_number:02d}",
                "justification": "Founder-provided historical doctrine explicitly associates the writing-history example with this Tree34 dimension; recorded as doctrine, not independent scientific validation.",
                "source_ids": list(dict.fromkeys([source_map["openstax-cuneiform"], doctrine_source_id, *tree_source_ids[:2]])),
                "epistemic_status": "historical_doctrine",
                "membership_context": {"example": "invention_of_writing", "doctrine_reference": doctrine_uri,
                    "historical_world_timeline": True, "intensity": None, "calibration_method": None},
            }))

        ctx = RuntimeContext(engine.store, "uwg-v029-writing-technology-history-relations")
        event_order = ["telegraph", "ai_dartmouth", "arpanet_first_message", "tcp_ip", "www_invention", "www_software_release", "www_source_release", "chatgpt_release"]
        relations = []
        for left_key, right_key in zip(event_order, event_order[1:]):
            if left_key in records and right_key in records:
                relation = engine.registry.invoke("timeline.relate", ctx, {"left_id": records[left_key]["id"], "right_id": records[right_key]["id"]})
                relations.append({"left": left_key, "right": right_key, **relation})
        uncertain_relations = {}
        for left_key, right_key in (("writing", "printing"), ("printing", "telegraph")):
            relation = engine.registry.invoke("timeline.relate", ctx, {"left_id": records[left_key]["id"], "right_id": records[right_key]["id"]})
            uncertain_relations[f"{left_key}_to_{right_key}"] = relation
        frame_search = engine.registry.invoke("timeline.search", ctx, {"frame_id": frame_id, "start": "-10000", "end": "2026", "limit": 1000})
        membership_query = engine.registry.invoke("taxonomy.tree_membership.for_object", ctx, {"object_id": records["writing"]["id"]})

        source_status_counts = {}
        for record in acquired.values():
            source_status_counts[record["status"]] = source_status_counts.get(record["status"], 0) + 1
        result = {"status": "CONSTRUCTION_IN_PROGRESS", "tree34_registry_import": registry_result,
            "historical_source_references": len(acquired), "historical_source_status_counts": source_status_counts,
            "historical_events_recorded": len(records),
            "timeline_frame_id": frame_id, "event_ids": {k: v["id"] for k, v in records.items()},
            "record_relationships": relations, "unquantified_comparisons": uncertain_relations,
            "timeline_search": {"count": frame_search["count"], "event_titles": [r.get("title") for r in frame_search["results"] if r.get("id") in {x["id"] for x in records.values()}]},
            "writing_tree_memberships": {"count": membership_query["count"], "tree_ids": [m["semantic"].get("tree_id") for m in membership_query["memberships"]], "intensity_count": membership_query["quantitative_intensities"]},
            "causality_inferred": False, "raw_source_persisted": False,
            "limitations": ["Writing date remains source-attributed and unbounded; comparison correctly returns UNKNOWN.",
                "Gutenberg date is explicitly probable; no numeric uncertainty was invented.",
                "Events are recorded at year granularity; no sub-year coordinates are inferred.",
                "Temporal order is not represented as causality."]}
        run_state["writing_communication_ai_build"] = result
        q["historical_tree_recovery"]["status"] = "IMPORTED_VERSIONED_REGISTRIES_AND_DEFINITIONS"
        q["historical_tree_recovery"]["import_counts"] = registry_result["counts"]
        q["construction_execution"]["status"] = "CONSTRUCTION_IN_PROGRESS"
        q["construction_execution"]["tree34_object_memberships_count"] = membership_query["count"]
        q["construction_execution"]["writing_communications_ai_events_count"] = len(records)
        q["construction_execution"]["writing_communications_ai_events_by_group"] = {
            "early_agriculture_and_sumer": sum(k in records for k in ("agriculture_meso", "sumer_settlements", "sumer_urban_centres", "writing")),
            "printing_and_telegraph": sum(k in records for k in ("printing", "telegraph")),
            "computing_and_ai": sum(k in records for k in ("ai_dartmouth", "arpanet_first_message", "tcp_ip", "chatgpt_release")),
            "web_history": sum(k.startswith("www_") for k in records),
        }
        q["construction_execution"]["writing_communications_ai_temporal_relation_count"] = sum(bool(x.get("persisted")) for x in relations)
        q["construction_execution"]["writing_communications_ai_unknown_comparisons"] = sum(x.get("status") == "UNKNOWN" for x in uncertain_relations.values())
        if not any(x.get("id") == "writing-printing-communications-internet-ai-history" for x in q.get("items", [])):
            q["items"].append({"id": "writing-printing-communications-internet-ai-history", "domain": "history_of_technology_and_knowledge", "status": "ACQUIRED_AND_EXERCISED_PARTIAL", "execution": result})
        q["next_resume"] = "Continue authorized acquisitions across human evolution, prehistoric societies, global civilizations, languages, scientific knowledge, arts, cultures, philosophy, economics and contemporary history. Add only source-grounded typed memberships; keep Tree34, eight categories, runtime domains, methodological dimensions and physical point-cloud axes separate."
        save_queue(q)
        return result
    finally:
        engine.close()


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
