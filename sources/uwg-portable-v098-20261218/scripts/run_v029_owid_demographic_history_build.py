"""Acquire attributed demographic-history material and add temporal candidates."""
from __future__ import annotations

import json
from pathlib import Path

from worldgraph import RuntimeEngine
from worldgraph.contracts import stable_identifier
from worldgraph.runtime import RuntimeContext

ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/"artifacts/v0.29/uwg_v029_candidate.sqlite3"
QUEUE=ROOT/"artifacts/v0.29/HISTORICAL_WORLD_TIMELINE_QUEUE_V0.29.json"
CAMPAIGN="v029-owid-demographic-history-20261203"
URI="https://ourworldindata.org/population-growth-over-time"
HOST="ourworldindata.org"
FRAME="fda4ec36-7fb2-548b-982b-b9136a265fe0"


def get_props(engine,source_id):
    rows=engine.store.db.execute("SELECT payload FROM nodes WHERE kind='semantic_proposition'").fetchall()
    return [json.loads(x[0]) for x in rows if json.loads(x[0]).get("source_id")==source_id]


def matching_ids(props,terms):
    result=[]
    for prop in props:
        text=" ".join(str(prop.get(k,"")) for k in ("subject","predicate","object_value")).casefold()
        if all(x.casefold() in text for x in terms): result.append(prop["id"])
    return result[:4]


def main():
    engine=RuntimeEngine(str(DB))
    try:
        terms_url="https://ourworldindata.org/about#reuse"
        if not engine.source_registry.permits(HOST):
            engine.source_registry.register(HOST,domains=["history","geography","demography","economics"],
                requests_per_minute=12,license="CC BY 4.0 for OWID content unless stated otherwise; underlying third-party data licenses remain source-specific",
                terms_url=terms_url,attribution="Our World in Data; authors Max Roser, Hannah Ritchie and Veronika Samborska; preserve dataset citations",
                provider="Our World in Data",independence_group="Our World in Data; underlying datasets separately attributed",source_role="secondary")
        engine.allowed_hosts=engine.source_registry.hosts()
        prior=engine.public_api.scientific_campaign("status",campaign_id=CAMPAIGN)
        if prior.get("status")=="NOT_FOUND":
            item={"domain":"history_geography_demography","title":"How has world population growth changed over time?",
                "url":URI,"host":HOST,"provider":"Our World in Data","group":"OWID-population-history",
                "acquisition_compatible":True,"ai_ingestion_restriction":False,"license_status":"identified",
                "redistribution_status":"no_raw_source_redistribution",
                "source_policy":{"scope":"process article text transiently; persist attributed candidate claims and limited representations only",
                    "license":"CC BY 4.0 for OWID article; third-party datasets retain their own licenses",
                    "terms_url":terms_url,"attribution":"Our World in Data; article authors Max Roser, Hannah Ritchie, Veronika Samborska",
                    "underlying_data_sources":["HYDE","Gapminder","United Nations World Population Prospects 2024"],
                    "raw_source_persisted":False,"third_party_visuals_or_bulk_data_persisted":False}}
            created=engine.public_api.scientific_campaign("create",campaign_id=CAMPAIGN,items=[item])
            if created.get("status")!="QUEUED":raise RuntimeError(f"campaign was not queued: {created}")
        acquisition=engine.public_api.scientific_campaign("run",campaign_id=CAMPAIGN,limit=1,max_characters=50000,retry_blocked=True)
        reconciliation=engine.public_api.scientific_campaign("reconcile",campaign_id=CAMPAIGN)
        status=engine.public_api.scientific_campaign("status",campaign_id=CAMPAIGN)
        job=status.get("jobs",[{}])[0]
        source_id=job.get("source_id")
        if not source_id or engine.store.node_kind(source_id)!="source":
            raise RuntimeError(f"OWID source acquisition did not produce a source record: {job}")
        props=get_props(engine,source_id); ids=[x["id"] for x in props]
        ctx=RuntimeContext(engine.store,f"{CAMPAIGN}:{source_id}")
        g1=engine.registry.invoke("semantic.g1_to_g2",ctx,{"source_id":source_id,"limit":1000})
        g2_ids=[x["id"] for x in g1.get("items",[]) if x.get("id")]
        g3=engine.registry.invoke("semantic.g2_to_g3",ctx,{"knowledge_ids":g2_ids,
            "label":"OWID world-population history source-attributed candidate model",
            "objective":"historical global population estimates, growth rates and projections","max_relations":160}) if g2_ids else {}
        typed=engine.registry.invoke("knowledge.world_representation_build",ctx,
            {"proposition_ids":ids,"source_id":source_id,"domain":"history_geography_demography",
             "representation_kind":"quantitative_temporal_demography","label":"OWID world population historical and projected claims"})
        composition=engine.registry.invoke("knowledge.compose",ctx,{"proposition_ids":ids,
            "label":"Attributed world population and growth history","domain":"history_geography_demography"}) if len(ids)>1 else {}
        summary=engine.registry.invoke("summary.compose",ctx,{"proposition_ids":ids,"source_id":source_id,
            "title":job.get("title","World population growth history"),"domain":"history_geography_demography"})

        anchors={"one_billion":matching_ids(props,["billion"]),"growth_peak":matching_ids(props,["1963"]),
            "eight_billion":matching_ids(props,["2022"]),"population_long_run":matching_ids(props,["12,000 years"])}
        specs=[
            {"key":"population_one_billion_around_1800","title":"World population estimated at around one billion around 1800",
             "description":"Our World in Data's narrative gives an estimate around 1800; its interactive/figure annotation gives a nearby year-level estimate. This record preserves the narrative's approximate statement rather than resolving the difference.",
             "year":"1800","precision":"Around 1800 as stated in the article narrative; approximate, no error range supplied.","kind":"observation",
             "locator":"How has world population growth changed over time? > long-run population narrative","terms":["one billion"]},
            {"key":"population_growth_peak_1963","title":"Global population growth-rate peak reported for 1963",
             "description":"Our World in Data attributes an estimated global population-growth-rate peak of about 2.3 percent per year to 1963, drawing on the cited UN World Population Prospects 2024 historical estimates. This is a source-attributed quantitative demographic claim, not an independently recomputed rate.",
             "year":"1963","precision":"Year and approximately 2.3% annual growth rate reported by the cited demographic series; measurement uncertainty not quantified here.","kind":"observation",
             "locator":"How has world population growth changed over time? > How has the world population growth rate changed?","terms":["1963"]},
            {"key":"population_eight_billion_2022","title":"World population estimated at eight billion in 2022",
             "description":"The Our World in Data population graphic marks the eight-billion milestone in 2022, based on the cited UN World Population Prospects 2024 series. The event is represented at year granularity and remains a source-attributed estimate.",
             "year":"2022","precision":"Year-level milestone as displayed in the article graphic; demographic estimate uncertainty not represented as a numeric interval.","kind":"observation",
             "locator":"How has world population growth changed over time? > world population graph and source line","terms":["2022"]},
        ]
        events=[]
        for spec in specs:
            related=matching_ids(props,spec["terms"])
            event=engine.registry.invoke("timeline.event.record",ctx,{
                "id":stable_identifier("uwg.v029.owid-demographic-event",source_id,spec["key"]),
                "title":spec["title"],"description":spec["description"],"domain":"world_history_geography_demography",
                "frame_id":FRAME,"start":spec["year"],"end":spec["year"],"uncertainty":{},
                "uncertainty_model":"unquantified","precision":spec["precision"],"source_ids":[source_id],
                "source_locator":spec["locator"],"event_time":spec["precision"],"epistemic_status":"asserted_in_source",
                "assertion_kind":spec["kind"],"related_record_ids":related})
            events.append(event)

        # A sourced projection is kept distinct from an observed event.
        projection=engine.registry.invoke("timeline.event.record",ctx,{
            "id":stable_identifier("uwg.v029.owid-demographic-projection",source_id,"nine-billion-2037"),
            "title":"UN medium-variant projection in OWID source: world population reaches about nine billion around 2037",
            "description":"Our World in Data's chart and text present a medium-variant projection for a global population of about nine billion around 2037. This is stored as a projection candidate with the source's model context, not as an observed future event.",
            "domain":"world_history_geography_demography","frame_id":FRAME,"start":"2037","end":"2037","uncertainty":{},
            "uncertainty_model":"unquantified","precision":"Projected year stated by OWID; no projection interval copied or independently evaluated.",
            "source_ids":[source_id],"source_locator":"How has world population growth changed over time? > population milestones / UN medium-fertility variant",
            "event_time":"projection around 2037 CE","epistemic_status":"asserted_in_source","assertion_kind":"projection",
            "related_record_ids":matching_ids(props,["2037"])})
        events.append(projection)
        representation=typed.get("representation",{})
        result={"status":status.get("status"),"campaign_id":CAMPAIGN,"source_id":source_id,"source_uri":URI,
            "source_license":"CC BY 4.0 for OWID content; third-party datasets separately licensed",
            "acquisition":acquisition,"reconciliation":reconciliation,"proposition_count":len(props),
            "g2_candidate_count":len(g2_ids),"g3_id":(g3.get("structure") or {}).get("id"),
            "typed_representation_id":representation.get("id"),"typed_components":{k:len(v) for k,v in representation.get("payload",{}).get("components",{}).items()},
            "composition_id":composition.get("composition_id"),"summary_id":(summary.get("summary") or {}).get("id"),
            "summary_claim_count":len((summary.get("summary") or {}).get("context",{}).get("claims",[])),
            "temporal_events":[{"id":x["id"],"title":x["title"],"frame_id":x["temporal"]["frame_id"],
                "start":x["temporal"]["start"],"uncertainty_model":x["temporal"]["uncertainty_model"],
                "assertion_kind":x["assertion_kind"],"related_record_ids":x["related_record_ids"]} for x in events],
            "source_text_persisted":False,"third_party_data_copied":False,"future_projection_promoted_to_observation":False,
            "limitations":["OWID article claims are attributed to authors and cited underlying datasets; chart and data reuse terms are kept separate.",
                "Demographic estimates and projected years retain source timing and uncertainty caveats; no new uncertainty margin was invented.",
                "The article's approximate narrative and graphic date variants are not forced into one exact date."]}
        out=ROOT/"artifacts/v0.29/owid_demographic_history_build_2026-12-03.json"
        out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        queue=json.loads(QUEUE.read_text(encoding="utf-8-sig"))
        queue["owid_demographic_history"]={"status":result["status"],"campaign_id":CAMPAIGN,
            "result_file":str(out.relative_to(ROOT)),"source_id":source_id,"source_text_persisted":False,
            "temporal_event_count":len(events),"g2_candidate_count":len(g2_ids),"g3_id":result["g3_id"],
            "summary_id":result["summary_id"],"license":"CC BY for OWID text; cited datasets remain separately licensed"}
        queue["overall_status"]="IN_PROGRESS";queue["freeze"]="HOLD";queue["release"]="HOLD"
        QUEUE.write_text(json.dumps(queue,ensure_ascii=False,indent=2)+"\n",encoding="utf-8-sig")
        print(json.dumps({"status":result["status"],"source_id":source_id,"propositions":len(props),
            "events":len(events),"g3":result["g3_id"],"summary":result["summary_id"],"result_file":str(out.relative_to(ROOT))},ensure_ascii=False))
    finally:engine.close()


if __name__=="__main__":main()
