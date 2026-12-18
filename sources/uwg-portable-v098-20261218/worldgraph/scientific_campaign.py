"""Persistent, governed scientific acquisition through UWG's canonical runtime.

This module adds campaign orchestration to the existing registry. It does not
create an acquisition client, store, or runtime of its own.
"""
from __future__ import annotations

from datetime import datetime, timezone
from urllib.parse import urlparse
import json

from .contracts import CapabilityDescriptor, WorldGraphRequest, stable_identifier, utc_now


def _payload(ctx, node_id: str) -> dict | None:
    value = ctx.store.get_node(node_id)
    return value if isinstance(value, dict) else None


def _job_id(campaign_id: str, url: str) -> str:
    return stable_identifier("worldgraph.v024.scientific_acquisition_job", campaign_id, url)


def _record_character_coverage(item: dict) -> tuple[int, int, bool]:
    context=item.get("context",{}) if isinstance(item.get("context",{}),dict) else {}
    coverage=context.get("coverage") or context.get("input_coverage") or {}
    if not isinstance(coverage,dict): return 0,0,False
    processed=max(int(coverage.get(key,0) or 0) for key in ("characters_processed","interpreted_characters"))
    available=max(int(coverage.get(key,0) or 0) for key in ("characters_available","accessible_characters"))
    return processed,available,bool(coverage.get("truncated") or available>processed>0)


def _substantive_comprehension(source_id: str, characters_processed: int, *, summary_id: str = "",
                               propositions=(), assertions=(), knowledge=()) -> bool:
    """A source record or placeholder is not comprehension without processed text."""
    return bool(source_id and int(characters_processed or 0) > 0 and
                (summary_id or propositions or assertions or knowledge))


def _latest_source_summaries(ctx, source_id: str) -> list[dict]:
    rows=ctx.store.db.execute("""
        SELECT n.payload FROM edges e JOIN nodes n ON n.id=e.target
        WHERE e.source=? AND e.predicate='SOURCE_FOR' AND n.kind='knowledge_summary'
        ORDER BY n.updated_at DESC,n.rowid DESC,e.rowid DESC
    """,(source_id,)).fetchall()
    return [json.loads(row[0]) for row in rows]


def install_scientific_campaign_capabilities(engine, registry) -> None:
    def create(ctx, data):
        campaign_id = str(data.get("campaign_id", "")).strip()
        items = data.get("items")
        if not campaign_id or not isinstance(items, list) or not items:
            raise ValueError("campaign_id and a non-empty items array are required")
        if len(items) > 500:
            raise ValueError("A campaign enqueue is limited to 500 items")
        existing = _payload(ctx, campaign_id)
        if existing and existing.get("kind") == "scientific_acquisition_campaign":
            raise ValueError("Campaign already exists; use status or resume")
        host_registry = ctx.metadata.get("source_registry") or engine.source_registry
        jobs = []
        for item in items:
            if not isinstance(item, dict):
                raise ValueError("Each campaign item must be an object")
            url = str(item.get("url", "")).strip()
            parsed = urlparse(url)
            host = (parsed.hostname or "").lower().rstrip(".")
            if parsed.scheme != "https" or not host or parsed.username or parsed.password:
                raise ValueError("Campaign sources must be credential-free HTTPS URLs")
            if not host_registry.permits(host):
                raise ValueError(f"Source host is not explicitly allowlisted: {host}")
            host_policy=next((policy for policy in host_registry.describe() if policy.get("host")==host),{})
            if host_policy.get("license","unassessed")=="unassessed" or not host_policy.get("terms_url") or not host_policy.get("attribution"):
                raise ValueError("The allowlisted source host needs an identified license, terms URL, and attribution")
            if item.get("acquisition_compatible") is not True:
                raise ValueError("A source must be explicitly classified acquisition_compatible=true")
            if item.get("ai_ingestion_restriction"):
                raise ValueError("Source is excluded by an AI-ingestion restriction")
            if item.get("license_status") not in {"identified", "public_domain_claimed", "open_license_identified"}:
                raise ValueError("Source license status must be identified before enqueue")
            jid = _job_id(campaign_id, url)
            job = {
                "id": jid,
                "campaign_id": campaign_id,
                "url": url,
                "local_file": "",
                "host": host,
                "domain": str(item.get("domain", "unknown")),
                "title": str(item.get("title", "")),
                "book_title": str(item.get("book_title", "")),
                "section": str(item.get("section", "")),
                "source_policy": dict(item.get("source_policy", {})),
                "license_status": item.get("license_status"),
                "acquisition_compatible": True,
                "ai_ingestion_restriction": False,
                "redistribution_status": item.get("redistribution_status", "review_required"),
                "status": "QUEUED",
                "attempts": 0,
                "created_at": utc_now(),
                "updated_at": utc_now(),
                "source_id": "",
                "summary_id": "",
                "knowledge_record_ids": [],
                "semantic_proposition_ids": [],
                "assertion_ids": [],
                "error": "",
            }
            ctx.store.put_node(job, "scientific_acquisition_job")
            jobs.append(jid)
        campaign = {
            "id": campaign_id,
            "kind": "scientific_acquisition_campaign",
            "version": "0.24",
            "status": "QUEUED",
            "job_ids": jobs,
            "domain_scope": sorted({str(item.get("domain", "unknown")) for item in items}),
            "source_count": len(jobs),
            "created_at": utc_now(),
            "updated_at": utc_now(),
            "source_body_persistence": False,
            "runtime": "canonical_UWG_registry_and_shared_SQLite_graph",
        }
        ctx.store.put_node(campaign, "scientific_acquisition_campaign")
        ctx.store.save_event("scientific_campaign.created", {"campaign_id": campaign_id, "job_ids": jobs, "source_body_persisted": False})
        return {"status": "QUEUED", "campaign_id": campaign_id, "job_ids": jobs, "source_count": len(jobs)}

    def status(ctx, data):
        campaign_id = str(data.get("campaign_id", "")).strip()
        campaign = _payload(ctx, campaign_id)
        if not campaign or campaign.get("kind") != "scientific_acquisition_campaign":
            return {"status": "NOT_FOUND", "campaign_id": campaign_id, "jobs": []}
        jobs = [_payload(ctx, jid) for jid in campaign.get("job_ids", [])]
        jobs = [job for job in jobs if job]
        counts = {}
        for job in jobs:
            counts[job.get("status", "UNKNOWN")] = counts.get(job.get("status", "UNKNOWN"), 0) + 1
        return {"status": campaign.get("status"), "campaign_id": campaign_id, "job_count": len(jobs), "status_counts": counts,
                "jobs": [{k: job.get(k) for k in ("id", "url", "domain", "title", "section", "status", "attempts", "source_id", "summary_id", "error")} for job in jobs]}

    def run(ctx, data):
        campaign_id = str(data.get("campaign_id", "")).strip()
        campaign = _payload(ctx, campaign_id)
        if not campaign or campaign.get("kind") != "scientific_acquisition_campaign":
            raise ValueError("Unknown campaign_id")
        limit = max(1, min(int(data.get("limit", 10)), 50))
        retry_blocked = bool(data.get("retry_blocked", False))
        max_characters = max(2000, min(int(data.get("max_characters", 120000)), 300000))
        requested_job_ids = data.get("job_ids")
        if requested_job_ids is not None:
            if not isinstance(requested_job_ids, list) or not requested_job_ids:
                raise ValueError("job_ids must be a non-empty list when provided")
            campaign_job_ids = set(campaign.get("job_ids", []))
            unknown_job_ids = sorted({str(job_id) for job_id in requested_job_ids} - campaign_job_ids)
            if unknown_job_ids:
                raise ValueError("job_ids must belong to the selected campaign")
            selected_job_ids = set(requested_job_ids)
        else:
            selected_job_ids = set(campaign.get("job_ids", []))
        jobs = []
        for jid in campaign.get("job_ids", []):
            if jid not in selected_job_ids:
                continue
            job = _payload(ctx, jid)
            if not job:
                continue
            # ACQUIRING is a persisted lease marker, not proof a worker is alive.
            # A resumed campaign reclaims these records after process interruption.
            if job.get("status") in {"QUEUED", "PARTIAL", "ACQUIRING"} or retry_blocked and job.get("status") in {"BLOCKED", "REJECTED"}:
                jobs.append(job)
        results = []
        for job in jobs[:limit]:
            ctx.checkpoint()
            current = dict(job)
            current.update({"status": "ACQUIRING", "attempts": int(current.get("attempts", 0)) + 1, "updated_at": utc_now(), "error": ""})
            ctx.store.put_node(current, "scientific_acquisition_job")
            policy = current.get("source_policy", {})
            request = WorldGraphRequest(
                query=f"Acquire and comprehend {current.get('title') or current['url']} for {current.get('domain')} knowledge development.",
                mode="research",
                source_urls=[] if current.get("local_file") else [current["url"]],
                source_files=[current["local_file"]] if current.get("local_file") else [],
                context={"domain": current.get("domain", "unknown"), "confront_sources": False,
                         "source_reuse_ttl_days": 0, "comprehension_max_characters": max_characters,
                         "scientific_campaign_id": campaign_id, "source_title": current.get("title", ""),
                         "license_status": current.get("license_status"), "source_policy": policy,
                         "source_uri_overrides": ({current["local_file"]: current["url"]} if current.get("local_file") else {})},
            )
            try:
                response = registry.invoke("world.query", ctx, request)
                journey = response.journey if isinstance(response.journey, dict) else {}
                sources = [item for item in response.records if isinstance(item, dict) and item.get("uri") == current["url"]]
                if not sources:
                    rows = ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='source' ORDER BY updated_at DESC LIMIT 10000").fetchall()
                    sources = [json.loads(row[0]) for row in rows if json.loads(row[0]).get("uri") == current["url"]]
                source_id = next((item.get("id") for item in sources if item.get("id")), "")
                represented = []
                if source_id:
                    for edge_row in ctx.store.db.execute("SELECT payload FROM edges WHERE source=? AND predicate='SOURCE_FOR'",(source_id,)).fetchall():
                        edge = json.loads(edge_row[0]); record_id = str(edge.get("object_id", ""))
                        if record_id and ctx.store.get_node(record_id): represented.append(ctx.store.get_node(record_id))
                records_for_source = represented or [item for item in response.records if isinstance(item,dict)]
                summaries = _latest_source_summaries(ctx,source_id) if source_id else []
                summary_ids = [item.get("id") for item in summaries]
                summary_id = summary_ids[0] if summary_ids else ""
                prop_ids = [item.get("id") for item in records_for_source if item.get("id") and ctx.store.node_kind(item.get("id")) == "semantic_proposition"]
                assertion_ids = [item.get("id") for item in records_for_source if item.get("id") and ctx.store.node_kind(item.get("id")) == "assertion"]
                knowledge_ids = [item.get("id") for item in records_for_source if item.get("id") and ctx.store.node_kind(item.get("id")) in {"knowledge","concept","phenomenon","method","mathematical_expression"}]
                chars = 0; available_chars = 0; partial_coverage = False
                coverage_records=summaries[:1] or records_for_source
                for item in coverage_records:
                    processed,available,truncated = _record_character_coverage(item)
                    chars=max(chars,processed); available_chars=max(available_chars,available)
                    partial_coverage = partial_coverage or truncated
                has_constructed_content=_substantive_comprehension(source_id,chars,summary_id=summary_id,
                    propositions=prop_ids,assertions=assertion_ids,knowledge=knowledge_ids)
                state = "COMPLETED_IN_SCOPE" if has_constructed_content and not partial_coverage else "PARTIAL" if source_id else "BLOCKED"
                current.update({"status": state, "updated_at": utc_now(), "source_id": source_id, "summary_id": summary_id,
                                "semantic_proposition_ids": list(dict.fromkeys(prop_ids)), "assertion_ids": list(dict.fromkeys(assertion_ids)),
                                "knowledge_record_ids": list(dict.fromkeys(knowledge_ids)), "characters_processed": chars,
                                "characters_available": available_chars,
                                "response_status": response.status, "limitations": list(response.limitations or []), "error": ""})
                if response.status == "error":
                    current["status"] = "BLOCKED"
                    current["error"] = ("canonical_world_query_error:"+str(response.answer))[:400]
                ctx.store.put_node(current, "scientific_acquisition_job")
                results.append({"job_id": current["id"], "status": current["status"], "source_id": source_id,
                                "summary_id": summary_id, "proposition_count": len(prop_ids), "assertion_count": len(assertion_ids),
                                "knowledge_record_count": len(knowledge_ids), "characters_processed": chars,
                                "limitation_count": len(current["limitations"]), "runtime_journey_mode": journey.get("mode", "unknown")})
            except Exception as exc:
                current.update({"status": "BLOCKED", "updated_at": utc_now(), "error": f"{type(exc).__name__}:{str(exc)[:350]}"})
                ctx.store.put_node(current, "scientific_acquisition_job")
                results.append({"job_id": current["id"], "status": "BLOCKED", "error": type(exc).__name__})
            ctx.store.save_event("scientific_campaign.job_finished", {"campaign_id": campaign_id, **results[-1], "source_body_persisted": False})
        refreshed = status(ctx, {"campaign_id": campaign_id})
        counts = refreshed["status_counts"]
        pending = set(counts) & {"QUEUED", "ACQUIRING", "PARTIAL"}
        failed = set(counts) & {"BLOCKED", "REJECTED"}
        all_done = refreshed["job_count"] > 0 and not pending
        campaign["status"] = ("COMPLETED_IN_SCOPE" if all_done and not failed and counts.get("COMPLETED_IN_SCOPE", 0)
                              else "PARTIAL" if results or failed else campaign.get("status", "QUEUED"))
        campaign["updated_at"] = utc_now()
        ctx.store.put_node(campaign, "scientific_acquisition_campaign")
        return {"status": campaign["status"], "campaign_id": campaign_id, "processed_count": len(results), "results": results,
                "remaining_counts": refreshed["status_counts"], "source_body_persisted": False}

    def resume(ctx, data):
        data = dict(data)
        data.setdefault("retry_blocked", False)
        return run(ctx, data)

    def attach_local_file(ctx, data):
        job_id = str(data.get("job_id", ""))
        path = str(data.get("path", ""))
        job = _payload(ctx, job_id)
        if not job or ctx.store.node_kind(job_id) != "scientific_acquisition_job":
            raise ValueError("Unknown acquisition job")
        if job.get("status") not in {"QUEUED", "PARTIAL", "ACQUIRING", "BLOCKED"}:
            raise ValueError("Only unfinished jobs can receive a local acquisition file")
        host_registry = ctx.metadata.get("source_registry") or engine.source_registry
        if not host_registry.permits(job.get("host", "")):
            raise ValueError("The external source host is no longer allowlisted")
        candidate = __import__("pathlib").Path(path).resolve(strict=True)
        roots = host_registry.file_roots()
        if not candidate.is_file() or not any(candidate == root or root in candidate.parents for root in roots):
            raise ValueError("Local source file must be a regular file within an explicitly authorized root")
        job["local_file"] = str(candidate)
        job["status"] = "QUEUED"
        job["updated_at"] = utc_now()
        job["transport"] = "OS-provided download staged locally; comprehension remains canonical UWG"
        ctx.store.put_node(job, "scientific_acquisition_job")
        ctx.store.save_event("scientific_campaign.local_file_attached", {"campaign_id":job.get("campaign_id"),"job_id":job_id,"source_url":job.get("url"),"file_hash_recorded_by_transport":True})
        return {"status":"QUEUED","job_id":job_id,"source_url":job.get("url"),"local_file_attached":True}

    def reconcile(ctx, data):
        campaign_id=str(data.get("campaign_id","")); campaign=_payload(ctx,campaign_id)
        if not campaign or campaign.get("kind")!="scientific_acquisition_campaign": raise ValueError("Unknown campaign_id")
        changes=[]
        for job_id in campaign.get("job_ids",[]):
            job=_payload(ctx,job_id)
            if not job: continue
            source_rows=ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='source' ORDER BY updated_at DESC LIMIT 10000").fetchall()
            source=next((json.loads(row[0]) for row in source_rows if json.loads(row[0]).get("uri")==job.get("url")),None)
            if not source: continue
            source_policy=job.get("source_policy",{})
            provider=source_policy.get("provider") or source_policy.get("attribution") or job.get("host","")
            source["provider"]=provider
            source["independence_group"]=source_policy.get("independence_group") or job.get("host","")
            source["source_role"]=source_policy.get("source_role","unassessed")
            source.setdefault("metadata",{})["source_policy"]={**source_policy,"provider":provider,"independence_group":source["independence_group"]}
            ctx.store.put_node(source,"source")
            records=[]
            for row in ctx.store.db.execute("SELECT payload FROM edges WHERE source=? AND predicate='SOURCE_FOR'",(source["id"],)).fetchall():
                edge=json.loads(row[0]); record=ctx.store.get_node(str(edge.get("object_id","")))
                if record: records.append(record)
            kinds={ctx.store.node_kind(item.get("id","")) for item in records}
            propositions=[item for item in records if ctx.store.node_kind(item.get("id",""))=="semantic_proposition"]
            assertions=[item for item in records if ctx.store.node_kind(item.get("id",""))=="assertion"]
            knowledge=[item for item in records if ctx.store.node_kind(item.get("id","")) in {"knowledge","concept","phenomenon","method","mathematical_expression"}]
            summaries=_latest_source_summaries(ctx,source["id"])
            chars=0; available_chars=0; partial_coverage=False
            coverage_records=summaries[:1] or records
            for item in coverage_records:
                processed,available,truncated=_record_character_coverage(item)
                chars=max(chars,processed); available_chars=max(available_chars,available)
                partial_coverage=partial_coverage or truncated
            new_status="COMPLETED_IN_SCOPE" if _substantive_comprehension(source["id"],chars,summary_id=summaries[0].get("id","") if summaries else "",propositions=propositions,assertions=assertions,knowledge=knowledge) and not partial_coverage else "PARTIAL"
            job.update({"source_id":source["id"],"summary_id":summaries[0].get("id","") if summaries else "",
                "semantic_proposition_ids":[x["id"] for x in propositions],"assertion_ids":[x["id"] for x in assertions],
                "knowledge_record_ids":[x["id"] for x in knowledge],"characters_processed":chars,"characters_available":available_chars,
                "status":new_status,"updated_at":utc_now(),"record_kinds":sorted(x for x in kinds if x)})
            ctx.store.put_node(job,"scientific_acquisition_job")
            changes.append({"job_id":job_id,"status":new_status,"source_id":source["id"],"summary_count":len(summaries),
                "proposition_count":len(propositions),"assertion_count":len(assertions),"knowledge_record_count":len(knowledge),"characters_processed":chars,"characters_available":available_chars})
        refreshed=status(ctx,{"campaign_id":campaign_id}); counts=refreshed["status_counts"]
        campaign["status"]="COMPLETED_IN_SCOPE" if counts and set(counts)<= {"COMPLETED_IN_SCOPE"} else "PARTIAL"
        campaign["updated_at"]=utc_now(); ctx.store.put_node(campaign,"scientific_acquisition_campaign")
        return {"campaign_id":campaign_id,"status":campaign["status"],"reconciled":changes,"status_counts":counts}

    def resume_dependencies(ctx, data):
        """Feed acquired records to explicitly linked unresolved cognitive problems."""
        campaign_id=str(data.get("campaign_id","")); campaign=_payload(ctx,campaign_id)
        if not campaign or campaign.get("kind")!="scientific_acquisition_campaign": raise ValueError("Unknown campaign_id")
        dependencies=data.get("dependencies")
        if not isinstance(dependencies,list) or not dependencies or len(dependencies)>100:
            raise ValueError("dependencies must be a non-empty bounded list of explicit job/problem links")
        campaign_jobs=set(campaign.get("job_ids",[])); results=[]; seen_problems=set()
        eligible={"DETECTED","CLASSIFIED","UNRESOLVED","AMBIGUOUS"}
        for item in dependencies:
            if not isinstance(item,dict): raise ValueError("Each dependency link must be an object")
            job_id=str(item.get("job_id","")); job=_payload(ctx,job_id)
            problem_ids=item.get("problem_ids")
            if job_id not in campaign_jobs or not job: raise ValueError("Every dependency job must belong to this campaign")
            if not isinstance(problem_ids,list) or not problem_ids or len(problem_ids)>50:
                raise ValueError("Each dependency link requires a bounded non-empty problem_ids list")
            acquired_ids=list(dict.fromkeys(str(rid) for rid in job.get("knowledge_record_ids",[]) if rid and ctx.store.get_node(str(rid))))
            if job.get("status") not in {"COMPLETED_IN_SCOPE","PARTIAL"} or not acquired_ids:
                results.append({"job_id":job_id,"status":"ACQUIRED_CONTEXT_UNAVAILABLE","resumed":[],"missing_record_ids":job.get("knowledge_record_ids",[])})
                continue
            for problem_id in dict.fromkeys(str(pid) for pid in problem_ids):
                ctx.checkpoint()
                if problem_id in seen_problems:
                    results.append({"job_id":job_id,"problem_id":problem_id,"status":"DUPLICATE_DEPENDENCY_LINK","resumed":False}); continue
                seen_problems.add(problem_id)
                problem=_payload(ctx,problem_id)
                if not problem or ctx.store.node_kind(problem_id)!="cognitive_reconstruction_problem":
                    results.append({"job_id":job_id,"problem_id":problem_id,"status":"PROBLEM_NOT_FOUND","resumed":False}); continue
                if problem.get("state") not in eligible:
                    results.append({"job_id":job_id,"problem_id":problem_id,"status":"PROBLEM_NOT_RESUMABLE","problem_state":problem.get("state"),"resumed":False}); continue
                original=problem.get("original_proposition",{})
                declared_sources=set(str(x) for x in problem.get("provenance_ids",[]) if x)
                declared_sources.update(str(x) for x in problem.get("missing_dependencies",[]) if x)
                declared_source=original.get("source_id")
                if declared_source: declared_sources.add(str(declared_source))
                if job.get("source_id") not in declared_sources:
                    results.append({"job_id":job_id,"problem_id":problem_id,"status":"DEPENDENCY_LINK_UNVERIFIED","resumed":False,"reason":"The acquired source is not an explicit source/dependency reference on the problem; no relation is inferred."}); continue
                result=registry.invoke("cognitive.reconstruct",ctx,{"problem_id":problem_id,"active_memory_ids":acquired_ids})
                results.append({"job_id":job_id,"problem_id":problem_id,"status":result.get("status"),"resumed":True,
                    "acquired_source_id":job.get("source_id"),"consumed_memory_record_ids":acquired_ids,
                    "reconstruction_result":result,"automatic_fact_promotion":False})
        ctx.store.save_event("scientific_campaign.dependencies_resumed",{"campaign_id":campaign_id,"results":[{"job_id":x.get("job_id"),"problem_id":x.get("problem_id"),"status":x.get("status"),"resumed":x.get("resumed",False)} for x in results]})
        return {"campaign_id":campaign_id,"status":"DEPENDENCIES_PROCESSED","results":results,"automatic_fact_promotion":False,
                "limitations":["Only explicit source/dependency links are followed; no source-to-problem relation is inferred.","Acquired records are passed as candidate memory to the existing resolver; they do not establish truth or rewrite source propositions."]}

    registry.register(CapabilityDescriptor(name="scientific_campaign.create", version="0.24", description="Persist an allowlist-checked scientific acquisition queue in the shared UWG graph", inputs=["campaign_id", "policy-identified source items"], outputs=["persistent campaign and acquisition jobs"]), create)
    registry.register(CapabilityDescriptor(name="scientific_campaign.status", version="0.24", description="Read resumable scientific acquisition state from the shared UWG graph", inputs=["campaign_id"], outputs=["job states and counts"]), status)
    registry.register(CapabilityDescriptor(name="scientific_campaign.run", version="0.24", description="Execute queued sources through the canonical world.query and content comprehension pipeline", inputs=["campaign_id", "optional source and character bounds"], outputs=["persistent acquisition results and comprehension identifiers"]), run)
    registry.register(CapabilityDescriptor(name="scientific_campaign.resume", version="0.24", description="Resume incomplete scientific acquisition jobs through the canonical runtime", inputs=["campaign_id"], outputs=["updated persistent acquisition state"]), resume)
    registry.register(CapabilityDescriptor(name="scientific_campaign.attach_local_file", version="0.24", description="Attach an authorized staged resource to a queued item so canonical UWG file acquisition and comprehension can run", inputs=["job_id", "authorized local file"], outputs=["queued job with source URI provenance"]), attach_local_file)
    registry.register(CapabilityDescriptor(name="scientific_campaign.reconcile", version="0.24", description="Reconcile campaign counters from persisted source-to-knowledge graph links", inputs=["campaign_id"], outputs=["source-derived job record counts and statuses"]), reconcile)
    registry.register(CapabilityDescriptor(name="scientific_campaign.resume_dependencies",version="0.29",description="Pass acquired canonical memory records into explicitly source-linked unresolved cognitive problems without automatic truth promotion",inputs=["campaign_id","explicit job/problem dependency links"],outputs=["resumed reconstruction attempts with source and memory provenance"]),resume_dependencies)
