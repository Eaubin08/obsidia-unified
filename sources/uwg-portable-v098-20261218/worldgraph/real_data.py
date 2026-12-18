"""Bounded acquisition adapters whose results enter the shared UWG graph."""
from __future__ import annotations

from datetime import date, timedelta
import re
from urllib.parse import urlencode
from urllib.parse import urlparse

from .acquisition import SourceRegistry, acquire
from .contracts import CapabilityDescriptor, ObservationRecord, SourceRecord, stable_identifier, utc_now


def install_real_data_capabilities(engine, registry):
    def openstax(ctx, data):
        if not bool(data.get("allow_acquisition", False)):
            raise ValueError("Set allow_acquisition=true to fetch the requested OpenStax section")
        url=str(data.get("url", "")); parsed=urlparse(url)
        if parsed.scheme!="https" or parsed.hostname!="openstax.org" or not re.fullmatch(r"/books/university-physics-volume-1/pages/[a-z0-9-]+/?",parsed.path):
            raise ValueError("Only University Physics Volume 1 section URLs are supported; other book licenses require separate review")
        source_registry=SourceRegistry(["openstax.org"])
        content=acquire(url,source_registry.hosts(),max_bytes=2_000_000,timeout=25,before_request=source_registry.before_request)
        if content.status<200 or content.status>=300 or not content.text.strip(): raise RuntimeError(f"OpenStax section was not available as readable content: HTTP {content.status}")
        title=str((content.metadata or {}).get("title") or parsed.path.rsplit("/",1)[-1])
        source=SourceRecord(id=content.source_id,uri=content.url,media_type=content.media_type,title=title,content_hash=content.content_hash,allowed=True,status="retrieved",domain=str(data.get("domain","physics")),source_type="open_educational_textbook_section",declared_reliability="unassessed",metadata={"provider":"OpenStax","license":"Check book-specific preface; University Physics Volume 1 is CC BY-NC-SA per its preface","retrieved_at":utc_now(),"html_metadata":content.metadata or {},"content_characters_transient":len(content.text)},access_conditions=content.access_conditions or {},extraction_status="html_readable_text",extraction_limits=["Only the requested section page was acquired.","Raw page text is not retained in the graph."],provenance_status="observed_read",provider="OpenStax",source_role="primary",independence_group="OpenStax-University-Physics-Volume-1")
        ctx.store.put_node(source,"source")
        result=registry.invoke("semantics.compose",ctx,{"source_id":source.id,"text":content.text,"domain":source.domain,"title":title,"coverage":{"source_id":source.id,"accessible_characters":len(content.text),"interpreted_characters":min(len(content.text),1_000_000),"section_count":1,"coverage_status":"one_section_page","retained_raw_content":False}})
        return {"status":"comprehended" if result.get("proposition_ids") or result.get("frame_ids") else "content_acquired_semantics_partial","source":source.model_dump(),"accessible_characters":len(content.text),"semantic_result":result,"raw_text_persisted":False,"attribution":"OpenStax, University Physics Volume 1; retain book-specific attribution and license notices."}
    def weather(ctx, data):
        # A fixed public, no-key endpoint. Date and numeric bounds are validated.
        lat=float(data.get("latitude",48.8566)); lon=float(data.get("longitude",2.3522))
        if not (-90<=lat<=90 and -180<=lon<=180): raise ValueError("Invalid WGS84 latitude/longitude")
        end=date.fromisoformat(str(data.get("end_date",date.today()-timedelta(days=2))))
        start=date.fromisoformat(str(data.get("start_date",end-timedelta(days=2))))
        if start>end or (end-start).days>6 or end>=date.today(): raise ValueError("Historical weather request must cover 1 to 7 completed days")
        variables=["temperature_2m","surface_pressure"]
        query=urlencode({"latitude":lat,"longitude":lon,"start_date":start.isoformat(),"end_date":end.isoformat(),"hourly":",".join(variables),"timezone":"UTC"})
        url="https://archive-api.open-meteo.com/v1/archive?"+query
        source_registry=SourceRegistry(["archive-api.open-meteo.com"])
        content=acquire(url,source_registry.hosts(),max_bytes=1_000_000,timeout=20,before_request=source_registry.before_request)
        if content.status<200 or content.status>=300 or not isinstance(content.structured_payload,dict): raise RuntimeError(f"Weather response was not a successful structured payload: HTTP {content.status}")
        body=content.structured_payload; hourly=body.get("hourly",{}); units=body.get("hourly_units",{}); times=hourly.get("time",[])
        source=SourceRecord(id=content.source_id,uri=content.url,media_type=content.media_type,title="Open-Meteo Historical Weather API response",content_hash=content.content_hash,allowed=True,status="retrieved",domain="geography",source_type="reanalysis_api",declared_reliability="provider_documented",metadata={"provider":"Open-Meteo","terms":"CC BY 4.0 attribution required","retrieved_at":utc_now(),"coordinates":{"latitude":lat,"longitude":lon},"dataset":"ERA5/ERA5-Land provider default; dataset identity not explicitly requested"},access_conditions=content.access_conditions or {},extraction_status="structured_json",extraction_limits=["Reanalysis estimates are not direct local instrument readings."],provenance_status="observed_read",provider="Open-Meteo",source_role="secondary",independence_group="Open-Meteo-reanalysis")
        ctx.store.put_node(source,"source")
        obs_ids=[]
        axis_dims={"temperature_2m":"temperature","surface_pressure":"pressure"}
        for i,stamp in enumerate(times):
            attrs={}
            for key in variables:
                vals=hourly.get(key,[])
                if i<len(vals) and isinstance(vals[i],(float,int)):
                    attrs[key]={"value":float(vals[i]),"unit":str(units.get(key,"unknown")),"dimension":axis_dims[key],"frame":"Open-Meteo ERA5 reanalysis"}
            if len(attrs)!=len(variables): continue
            oid=stable_identifier("worldgraph.v017.weather_observation",url,stamp,attrs)
            observation=ObservationRecord(id=oid,source_id=content.source_id,modality="numeric",observation_type="reanalysis_estimate",attributes=attrs,locator=f"hourly.time[{i}]={stamp}",epistemic_status="observed_in_provider_dataset",provenance_ids=[content.source_id],context={"timestamp":stamp,"latitude":lat,"longitude":lon,"coordinate_frame":"WGS84","data_independence":"single_provider_reanalysis","not_direct_station_measurement":True})
            ctx.store.put_node(observation,"observation"); obs_ids.append(oid)
        point_result=registry.invoke("memory.construct_pointcloud",ctx,{"observation_ids":obs_ids,"axes":variables,"space_id":stable_identifier("worldgraph.v017.weather_space",lat,lon,start.isoformat(),end.isoformat())}) if obs_ids else {"status":"no_compatible_observations","point_ids":[]}
        space_id=stable_identifier("worldgraph.v017.weather_space",lat,lon,start.isoformat(),end.isoformat())
        if point_result.get("point_ids"):
            registry.invoke("native_memory.record",ctx,{"id":space_id,"category":"representation","label":"Open-Meteo temperature and pressure observation space","referenced_ids":[content.source_id,*obs_ids[:100]],"provenance_ids":[content.source_id],"epistemic_status":"observed","context":{"domain":"meteorology","coordinate_frame":"WGS84 for site; UTC for time","source_data":"reanalysis_estimates","metric_status":"not_declared_across_heterogeneous_physical_dimensions","cross_axis_distance_enabled":False},"payload":{"space_id":space_id,"axes":[{"name":"temperature_2m","unit":str(units.get("temperature_2m","unknown")),"dimension":"temperature"},{"name":"surface_pressure","unit":str(units.get("surface_pressure","unknown")),"dimension":"pressure"}],"point_ids":point_result["point_ids"],"time_axis":"hourly UTC locator","synthetic_coordinates":False}})
        ctx.store.save_event("acquisition.real_quantitative_data_integrated",{"source_id":content.source_id,"observation_ids":obs_ids,"point_ids":point_result.get("point_ids",[]),"source_body_retained":False})
        return {"status":"acquired_and_points_constructed" if point_result.get("count",0) else "acquired_without_points","source":source.model_dump(),"observation_ids":obs_ids,"pointcloud":point_result,"space_id":space_id if point_result.get("point_ids") else "","attribution":"Open-Meteo, CC BY 4.0; cite provider and selected reanalysis dataset before redistribution.","raw_response_persisted":False,"reanalysis_not_direct_observation":True}

    def etymology(ctx, data):
        term=str(data.get("term","")).strip()
        if not term or len(term)>120: raise ValueError("A term of 1 to 120 characters is required")
        from urllib.parse import urlencode
        query=urlencode({"action":"parse","prop":"wikitext","page":term,"format":"json","formatversion":"2"})
        url="https://en.wiktionary.org/w/api.php?"+query
        source_registry=SourceRegistry(["en.wiktionary.org"])
        content=acquire(url,source_registry.hosts(),max_bytes=1_000_000,timeout=20,before_request=source_registry.before_request)
        payload=content.structured_payload
        if content.status<200 or content.status>=300 or not isinstance(payload,dict) or not payload.get("parse"):
            return {"status":"not_found_or_unavailable","term":term,"http_status":content.status,"raw_response_persisted":False}
        parsed=payload["parse"]; raw_wikitext=parsed.get("wikitext",""); wikitext=str(raw_wikitext.get("*","") if isinstance(raw_wikitext,dict) else raw_wikitext)
        lines=wikitext.splitlines(); start=next((i for i,line in enumerate(lines) if re.fullmatch(r"={3,4}\s*Etymology(?:\s+\d+)?\s*={3,4}",line.strip(),re.I)),None)
        section=[]
        if start is not None:
            for line in lines[start+1:]:
                if re.match(r"^={2,4}\s*[^=].*?={2,4}\s*$",line.strip()): break
                if line.strip(): section.append(line.strip())
        section_text=" ".join(section)[:12000]
        templates=[]
        for match in re.finditer(r"\{\{(inh|bor|der|compound|affix|calque)\|([^{}]{1,500})\}\}",section_text,re.I):
            pieces=[x.strip() for x in match.group(2).split("|")]
            templates.append({"template":match.group(1).lower(),"parameters":pieces,"source_locator":f"Wiktionary:parse/Etymology/template:{match.start()}"})
        source=SourceRecord(id=content.source_id,uri=content.url,media_type=content.media_type,title=f"English Wiktionary entry: {term}",content_hash=content.content_hash,allowed=True,status="retrieved",domain="linguistics",source_type="lexicographic_api",metadata={"provider":"English Wiktionary","page_id":parsed.get("pageid"),"revision_id":parsed.get("revid"),"license":"CC BY-SA and GFDL; preserve attribution and applicable share-alike terms"},access_conditions=content.access_conditions or {},extraction_status="structured_wikitext",extraction_limits=["Only the first English etymology section was inspected.","Template parameters are source claims and were not independently validated."],provenance_status="observed_read",provider="Wiktionary",source_role="secondary",independence_group="Wiktionary")
        ctx.store.put_node(source,"source")
        eid=stable_identifier("worldgraph.v017.etymology",content.source_id,term,parsed.get("revid"))
        record={"id":eid,"term":term,"language":"en","source_id":content.source_id,"origin_forms":templates,"section_present":start is not None,"section_hash":__import__("hashlib").sha256(section_text.encode("utf-8")).hexdigest() if section_text else "","source_locator":"English/Etymology section","status":"source_attested_candidate" if templates else "section_without_supported_origin_template" if start is not None else "etymology_section_missing","page_id":parsed.get("pageid"),"revision_id":parsed.get("revid"),"raw_section_persisted":False,"independent_validation":False,"license_attribution_required":True}
        ctx.store.put_node({"id":eid,"label":f"Etymology candidate: {term}","record_type":"etymological_knowledge","payload":record,"context":{"domain":"linguistics","epistemic_status":"asserted_in_source","provenance_ids":[content.source_id],"license":"CC BY-SA/GFDL attribution required"}},"etymological_knowledge")
        symbol_id=stable_identifier("worldgraph.v017.lexical_symbol",content.source_id,term)
        registry.invoke("native_memory.record",ctx,{"id":symbol_id,"category":"symbol","label":term,"referenced_ids":[eid],"provenance_ids":[content.source_id],"epistemic_status":"asserted_in_source","context":{"language":"en","domain":"linguistics","source_id":content.source_id},"payload":{"form":term,"notation":"lexical_form","meaning_record_id":eid,"language":"en","etymology_status":record["status"]}})
        ctx.store.save_event("etymology.source_acquired",{"record_id":eid,"source_id":content.source_id,"template_count":len(templates),"raw_section_persisted":False})
        return {"status":record["status"],"source":source.model_dump(),"record":record,"attribution":"English Wiktionary contributors; CC BY-SA/GFDL terms apply.","raw_response_persisted":False}

    registry.register(CapabilityDescriptor(name="acquisition.weather_pointcloud",version="0.17",description="Acquire a bounded public Open-Meteo archive response and create provenance-linked reanalysis observations and native points",inputs=["coordinates","completed date range"],outputs=["SourceRecord","ObservationRecord","native points"]),weather)
    registry.register(CapabilityDescriptor(name="content.acquire_openstax_section",version="0.17",description="Acquire one explicitly authorized section from an exact OpenStax book URL and pass transient text to the canonical semantic composition capability",inputs=["exact section URL","allow_acquisition=true"],outputs=["SourceRecord","propositions","summary candidate"]),openstax)
    registry.register(CapabilityDescriptor(name="etymology.acquire",version="0.17",description="Retrieve one English Wiktionary etymology page through its public API and persist attributed source claims without raw text",inputs=["term"],outputs=["SourceRecord","etymological_knowledge candidate"]),etymology)
