"""Extend shared UWG chronology with attributed world-history and science events."""
from __future__ import annotations

import json
from pathlib import Path

from worldgraph import RuntimeEngine
from worldgraph.contracts import stable_identifier
from worldgraph.runtime import RuntimeContext

ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/"artifacts/v0.29/uwg_v029_candidate.sqlite3"
OUT=ROOT/"artifacts/v0.29/scientific_history_timeline_extension_2026-12-03.json"
QUEUE=ROOT/"artifacts/v0.29/HISTORICAL_WORLD_TIMELINE_QUEUE_V0.29.json"
CALENDAR_FRAME="fda4ec36-7fb2-548b-982b-b9136a265fe0"
BP_FRAME="389a0fcc-4052-5dd3-9415-8388117e5d77"
OPENSTAX_HISTORY="5d0e16ce-f022-541a-b4b1-2a4110086014"
OPENSTAX_MATH="36bb47eb-1df0-52d2-a673-12f9670337d1"
OPENSTAX_EVOLUTION="bc864207-57d5-5b84-a3de-a5bbbdb3efac"


def source_propositions(engine, source_id):
    rows=engine.store.db.execute("SELECT payload FROM nodes WHERE kind='semantic_proposition'").fetchall()
    return [json.loads(row[0]) for row in rows if json.loads(row[0]).get("source_id")==source_id]


def related_ids(props, terms):
    result=[]
    for prop in props:
        text=" ".join(str(prop.get(k,"")) for k in ("subject","predicate","object_value")).casefold()
        if all(term.casefold() in text for term in terms): result.append(prop["id"])
    return result[:4]


def event(engine, *, title, description, frame_id, source_id, start, end=None,
          precision, uncertainty_model="unquantified", locator, event_time,
          domain, related=(), record_type="world_event"):
    ctx=RuntimeContext(engine.store,"uwg-v029-science-history-timeline")
    return engine.registry.invoke("timeline.event.record",ctx,{
        "id":stable_identifier("uwg.v029.science-history-event",frame_id,title,start,end,source_id),
        "title":title,"description":description,"domain":domain,"frame_id":frame_id,
        "start":str(start),"end":str(end if end is not None else start),"uncertainty":{},
        "uncertainty_model":uncertainty_model,"precision":precision,"source_ids":[source_id],
        "source_locator":locator,"event_time":event_time,"epistemic_status":"asserted_in_source",
        "assertion_kind":"historical_description","related_record_ids":list(related),
        "record_type":record_type})


def run():
    engine=RuntimeEngine(str(DB))
    try:
        created=[]
        history=source_propositions(engine,OPENSTAX_HISTORY)
        math=source_propositions(engine,OPENSTAX_MATH)
        evolution=source_propositions(engine,OPENSTAX_EVOLUTION)
        created.append(event(engine,title="Agriculture adopted by some human populations (approximate 12,000 years before present)",
            description="OpenStax's historical synthesis states that some modern human populations adopted agriculture about twelve thousand years ago and explicitly notes that the reasons remain imperfectly understood. This approximate age is kept in the years-before-present frame without invented bounds or calendar conversion.",
            frame_id=BP_FRAME,source_id=OPENSTAX_HISTORY,start="12000",
            precision="Approximate age stated as about 12,000 years before present; no numerical error range supplied.",
            locator="World History Volume 1 > 2.3 The Neolithic Revolution > opening section",
            event_time="about 12,000 years before present",domain="world_history_and_human_societies",
            related=related_ids(history,["agriculture"])[:4]))
        created.append(event(engine,title="Darwin and Wallace present papers on natural selection",
            description="OpenStax's biology history section says Darwin and Wallace presented papers discussing natural selection to the Linnean Society in 1858. The record preserves the source's year-level resolution.",
            frame_id=CALENDAR_FRAME,source_id=OPENSTAX_EVOLUTION,start="1858",
            precision="Year stated by source; stored at year granularity.",uncertainty_model="exact",
            locator="Biology 2e > 18.1 Understanding Evolution > Charles Darwin and Natural Selection",
            event_time="1858 CE",domain="history_of_biology_and_science",
            related=related_ids(evolution,["natural selection"])))
        created.append(event(engine,title="Darwin's On the Origin of Species published",
            description="OpenStax's biology history section dates publication of Darwin's On the Origin of Species to 1859. The source-attributed event does not imply that publication alone settled subsequent scientific debate.",
            frame_id=CALENDAR_FRAME,source_id=OPENSTAX_EVOLUTION,start="1859",
            precision="Year stated by source; stored at year granularity.",uncertainty_model="exact",
            locator="Biology 2e > 18.1 Understanding Evolution > Charles Darwin and Natural Selection",
            event_time="1859 CE",domain="history_of_biology_and_science",
            related=related_ids(evolution,["On the Origin of Species"])))
        created.append(event(engine,title="Zero used as a numeral in calculations in India (source-reported fifth century CE)",
            description="The OpenStax algebra section places the addition of zero to the number system and its use as a numeral in calculations in India in about the fifth century CE. The interval is retained at century granularity, with no finer date asserted.",
            frame_id=CALENDAR_FRAME,source_id=OPENSTAX_MATH,start="400",end="499",
            precision="Source reports about the fifth century CE; represented as the corresponding century interval, without a point date.",
            locator="Algebra and Trigonometry 2e > 1.1 Real Numbers > opening historical overview",
            event_time="about fifth century CE",domain="history_of_mathematics",
            related=related_ids(math,["zero"])))
        created.append(event(engine,title="Negative numbers used for equations and debts in India (source-reported seventh century CE)",
            description="The OpenStax algebra section states that negative numbers were used in India in the seventh century CE for equations and commercial debts. The event remains a source-attributed historical assertion at century granularity.",
            frame_id=CALENDAR_FRAME,source_id=OPENSTAX_MATH,start="600",end="699",
            precision="Source reports the seventh century CE; represented as the corresponding century interval, without a point date.",
            locator="Algebra and Trigonometry 2e > 1.1 Real Numbers > opening historical overview",
            event_time="seventh century CE",domain="history_of_mathematics",
            related=related_ids(math,["negative numbers"])))

        ctx=RuntimeContext(engine.store,"uwg-v029-science-history-temporal-links")
        published=engine.registry.invoke("timeline.compare",ctx,{"left_id":created[1]["id"],"right_id":created[2]["id"]})
        relation=engine.registry.invoke("timeline.relate",ctx,{"left_id":created[1]["id"],"right_id":created[2]["id"]})
        results={"status":"BUILT_CANDIDATE","event_ids":[x["id"] for x in created],
            "events":[{"id":x["id"],"title":x["title"],"frame_id":x["temporal"]["frame_id"],
                "interval":[x["temporal"]["start"],x["temporal"]["end"]],"uncertainty_model":x["temporal"]["uncertainty_model"],
                "source_ids":x["source_ids"],"related_record_ids":x["related_record_ids"]} for x in created],
            "darwin_wallace_to_publication_comparison":published,
            "darwin_wallace_to_publication_relation":relation,
            "agriculture_date_calendar_conversion":"not performed; source age retained in BP frame",
            "science_truth_promoted":False,"causality_inferred":False}
        OUT.write_text(json.dumps(results,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        q=json.loads(QUEUE.read_text(encoding="utf-8-sig"))
        q["scientific_history_timeline_extension"]={"status":results["status"],"result_file":str(OUT.relative_to(ROOT)),
            "event_count":len(created),"temporal_relation_count":int(bool(relation.get("persisted"))),
            "events":results["events"],"date_conversion_policy":"same-frame only; BP age not converted to calendar years"}
        q["overall_status"]="IN_PROGRESS";q["freeze"]="HOLD";q["release"]="HOLD"
        QUEUE.write_text(json.dumps(q,ensure_ascii=False,indent=2)+"\n",encoding="utf-8-sig")
        print(json.dumps(results,ensure_ascii=False))
    finally: engine.close()


if __name__=="__main__": run()
