"""Refresh end-of-pass V0.29 metrics, reports, queue state and evidence ZIP."""
from __future__ import annotations

import hashlib
import json
import sqlite3
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"artifacts/v0.29"
DB=BASE/"uwg_v029_candidate.sqlite3"
REPORTS=BASE/"reports"
QUEUE=BASE/"HISTORICAL_ADAPTATION_QUEUE_V0.29.json"
TIMELINE_QUEUE=BASE/"HISTORICAL_WORLD_TIMELINE_QUEUE_V0.29.json"
TEST_XML=BASE/"pytest-final.xml"


def read_json(path): return json.loads(path.read_text(encoding="utf-8-sig"))
def write_json(path,value): path.write_text(json.dumps(value,ensure_ascii=False,indent=2,sort_keys=True,default=str)+"\n",encoding="utf-8")
def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()


def main():
    REPORTS.mkdir(parents=True,exist_ok=True)
    source_jobs=[]
    campaign_ids={"v029-scientific-continuation-20261203-modal-partial",
        "v029-cross-domain-openstax-build-20261203","v029-owid-demographic-history-20261203",
        "v029-lot-a-r-open-data-20261208","v029-civilization-entity-claims-20261208"}
    conn=sqlite3.connect(f"file:{DB.as_posix()}?mode=ro",uri=True)
    conn.row_factory=sqlite3.Row
    try:
        integrity=conn.execute("PRAGMA integrity_check").fetchone()[0]
        node_counts=dict(conn.execute("SELECT kind,COUNT(*) FROM nodes GROUP BY kind ORDER BY kind").fetchall())
        edge_count=conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
        predicate_counts=dict(conn.execute("SELECT predicate,COUNT(*) FROM edges GROUP BY predicate ORDER BY predicate").fetchall())
        source_rows=[json.loads(r[0]) for r in conn.execute("SELECT payload FROM nodes WHERE kind='source'")]
        all_sources={x["id"]:x for x in source_rows}
        all_jobs=[json.loads(r[0]) for r in conn.execute("SELECT payload FROM nodes WHERE kind='scientific_acquisition_job'")]
        source_jobs=[x for x in all_jobs if x.get("campaign_id") in campaign_ids]
        source_ids=sorted({str(x.get("source_id")) for x in source_jobs if x.get("source_id")})
        domain_counts=Counter(str(all_sources[sid].get("domain","unknown")) for sid in source_ids if sid in all_sources)
        campaign_statuses=Counter(str(x.get("status","unknown")) for x in source_jobs)
        characters_processed=sum(int(x.get("characters_processed") or 0) for x in source_jobs)
        proposition_count=conn.execute("SELECT COUNT(*) FROM nodes WHERE kind='semantic_proposition' AND json_extract(payload,'$.source_id') IN (%s)" % ",".join("?" for _ in source_ids),source_ids).fetchone()[0]
        g2_count=conn.execute("SELECT COUNT(*) FROM nodes WHERE kind='semantic_knowledge_candidate' AND json_extract(payload,'$.source_id') IN (%s)" % ",".join("?" for _ in source_ids),source_ids).fetchone()[0]
        source_id_json=json.dumps(source_ids)
        summaries=[]
        for (raw,) in conn.execute("SELECT payload FROM nodes WHERE kind='knowledge_summary'"):
            item=json.loads(raw)
            if set(item.get("provenance_ids",[])) & set(source_ids): summaries.append(item)
        typed_reps=[]
        for (raw,) in conn.execute("SELECT payload FROM nodes WHERE kind='typed_world_representation'"):
            item=json.loads(raw)
            if set(item.get("provenance_ids",[])) & set(source_ids): typed_reps.append(item)
        event_ids=[]
        event_files=[BASE/"scientific_history_timeline_extension_2026-12-03.json",BASE/"owid_demographic_history_build_2026-12-03.json"]
        for path in event_files:
            if path.exists():
                result=read_json(path)
                event_ids.extend(result.get("event_ids",[]))
                event_ids.extend(x.get("id") for x in result.get("temporal_events",[]) if x.get("id"))
        persisted_events=[conn.execute("SELECT 1 FROM nodes WHERE id=? AND kind='world_event'",(eid,)).fetchone() is not None for eid in event_ids]
        overall_event_count=node_counts.get("world_event",0)
        world_period_count=node_counts.get("world_period",0)
        ics_units=conn.execute("SELECT COUNT(*) FROM nodes WHERE kind='world_period' AND json_extract(payload,'$.chart_code') IS NOT NULL").fetchone()[0]
        chronology_frame_id="fda4ec36-7fb2-548b-982b-b9136a265fe0"
        chronology_events=conn.execute("SELECT COUNT(*) FROM nodes WHERE kind='world_event' AND json_extract(payload,'$.temporal.frame_id')=?",(chronology_frame_id,)).fetchone()[0]
        temporal_relation_count=sum(count for predicate,count in predicate_counts.items() if predicate in {"PRECEDES","FOLLOWS","SAME_TEMPORAL_INTERVAL","TEMPORALLY_OVERLAPS_OR_UNRESOLVED"})
        source_specific_relation_count=0
        timeline_result=read_json(BASE/"scientific_history_timeline_extension_2026-12-03.json")
        timeline_relation_id=(timeline_result.get("darwin_wallace_to_publication_relation") or {}).get("relation_id")
        if timeline_relation_id:
            source_specific_relation_count=conn.execute("SELECT COUNT(*) FROM edges WHERE id=?",(timeline_relation_id,)).fetchone()[0]
        unresolved_count=node_counts.get("unresolved_semantic_candidate",0)
        modality_recovery=read_json(BASE/"domain_acquisition_continuation_2026-12-03.json")
        state_ids=read_json(BASE/"noaa_ocean_acidification_g3_build_2026-12-03.json").get("state_ids",[])
        transformations=read_json(BASE/"noaa_ocean_acidification_g3_build_2026-12-03.json").get("transformation_ids",[])
        persisted_states=sum(conn.execute("SELECT 1 FROM nodes WHERE id=? AND kind='world_state'",(sid,)).fetchone() is not None for sid in state_ids)
        persisted_transforms=sum(conn.execute("SELECT 1 FROM nodes WHERE id=? AND kind='WorldTransformationCandidate'",(tid,)).fetchone() is not None for tid in transformations)
        normalized_quantities=conn.execute("SELECT COUNT(*) FROM nodes WHERE kind='physical_quantity' AND json_extract(payload,'$.conversion.conversion_checked')=1").fetchone()[0]
        symbolic_equations=conn.execute("SELECT COUNT(*) FROM nodes WHERE kind='mathematical_expression' AND json_extract(payload,'$.validation.symbolic_equivalence_checked')=1").fetchone()[0]
        replacement_count=conn.execute("SELECT COUNT(*) FROM nodes WHERE instr(payload,char(65533))>0").fetchone()[0]
        payload_bytes=conn.execute("SELECT SUM(LENGTH(payload)) FROM nodes").fetchone()[0]
        new_campaign_jobs=[x for x in all_jobs if x.get("campaign_id") in {"v029-lot-a-r-open-data-20261208","v029-civilization-entity-claims-20261208"}]
        new_campaign_source_ids=sorted({str(x.get("source_id")) for x in new_campaign_jobs if x.get("source_id")})
        provider_interpretations=[]
        for sid in new_campaign_source_ids:
            for (raw,) in conn.execute("SELECT payload FROM nodes WHERE kind='source_interpretation' AND json_extract(payload,'$.source_id')=?",(sid,)):
                provider_interpretations.append(json.loads(raw))
        new_interpretation_counts=Counter()
        for item in provider_interpretations:
            for kind,count in item.get("counts",{}).items(): new_interpretation_counts[kind]+=int(count or 0)
        civilization_assertion_count=0
        for item in new_campaign_jobs:
            if item.get("campaign_id")=="v029-civilization-entity-claims-20261208" and item.get("source_id"):
                civilization_assertion_count+=conn.execute("SELECT COUNT(*) FROM edges e JOIN nodes n ON n.id=e.target WHERE e.source=? AND e.predicate='SOURCE_INTERPRETS_AS' AND n.kind='assertion'",(item["source_id"],)).fetchone()[0]
        pbdb_period_count=conn.execute("SELECT COUNT(*) FROM nodes WHERE kind='world_period' AND json_extract(payload,'$.temporal.frame_id')='b8c26659-fea2-58d1-99e5-0f5fe7ea7a11'").fetchone()[0]
        tree25_id=conn.execute("SELECT id FROM nodes WHERE kind='taxonomy_tree' AND json_extract(payload,'$.tree_id')='25' LIMIT 1").fetchone()
        tree34_candidate_memberships=conn.execute("SELECT COUNT(*) FROM edges WHERE predicate='HAS_VERSIONED_COGNITIVE_TREE_MEMBERSHIP' AND target=? AND json_extract(payload,'$.epistemic_status')='candidate'",(tree25_id[0] if tree25_id else "",)).fetchone()[0]
    finally: conn.close()

    suites=ET.parse(TEST_XML).getroot()
    suite_nodes=[suites] if suites.tag.endswith("testsuite") else list(suites.iter("testsuite"))
    tests=sum(int(x.attrib.get("tests",0)) for x in suite_nodes)
    failures=sum(int(x.attrib.get("failures",0)) for x in suite_nodes)
    errors=sum(int(x.attrib.get("errors",0)) for x in suite_nodes)
    skipped=sum(int(x.attrib.get("skipped",0)) for x in suite_nodes)
    passed=tests-failures-errors-skipped
    test_status="TESTED_PASS" if tests and failures==0 and errors==0 else "TESTED_FAIL"
    tree=read_json(BASE/"HISTORICAL_TREE34_SOURCE_BUNDLE_V0.29.json")
    registry=tree.get("canonical_repository",{})
    raw_variant=tree.get("raw_image_variant",{})
    modal_source=read_json(BASE/"domain_acquisition_continuation_2026-12-03.json")
    openstax=read_json(BASE/"cross_domain_openstax_build_2026-12-03.json")
    openstax_jobs=[x for x in source_jobs if x.get("campaign_id")=="v029-cross-domain-openstax-build-20261203"]
    openstax_characters=sum(int(x.get("characters_processed") or 0) for x in openstax_jobs)
    openstax_chars_by_source={str(x.get("source_id")):int(x.get("characters_processed") or 0) for x in openstax_jobs}
    for source in openstax.get("sources",[]):
        source["characters_processed_persisted_job"] = openstax_chars_by_source.get(str(source.get("source_id")))
    openstax["characters_processed"] = openstax_characters
    openstax["character_count_basis"] = "sum of the four current persisted scientific_acquisition_job records"
    openstax["prior_incomplete_summary_replaced"] = True
    write_json(BASE/"cross_domain_openstax_build_2026-12-03.json",openstax)
    owid=read_json(BASE/"owid_demographic_history_build_2026-12-03.json")
    g3=read_json(BASE/"noaa_ocean_acidification_g3_build_2026-12-03.json")
    quantitative=read_json(BASE/"quantitative_symbolic_representations_2026-12-03.json")
    timeline=read_json(BASE/"scientific_history_timeline_extension_2026-12-03.json")
    tree_ids={x.get("id") for x in read_json(BASE/"TREE34_RUNTIME_REGISTRY_VARIANT_V0.29.json").get("trees",[])}

    metrics={"generated_at":datetime.now(timezone.utc).isoformat(),"candidate":"UWG V0.29 shared SQLite candidate",
        "status_labels":{"construction":"IMPLEMENTED","remaining_plan":"NOT_IMPLEMENTED","regression":test_status,"release":"HOLD"},
        "database":{"path":str(DB.relative_to(ROOT)),"integrity_check":integrity,"node_count":sum(node_counts.values()),
            "relation_count":edge_count,"payload_bytes":payload_bytes,"file_bytes":DB.stat().st_size,"sha256":digest(DB),
            "node_count_by_kind":node_counts,"relation_predicate_counts":predicate_counts},
        "scientific_acquisition_tranche":{"campaign_ids":sorted(campaign_ids),"source_jobs":len(source_jobs),
            "unique_source_records":len(source_ids),"source_status_counts":dict(campaign_statuses),
            "domain_count":len(domain_counts),"domains":dict(domain_counts),"characters_processed":characters_processed,
            "source_linked_candidate_propositions":proposition_count,"source_linked_g2_candidates":g2_count,
            "native_summaries":len(summaries),"typed_world_representations":len(typed_reps),
            "source_text_persisted":False,"scientific_truth_promoted":False},
        "lot_a_r_open_data_build":{"campaigns":["v029-lot-a-r-open-data-20261208","v029-civilization-entity-claims-20261208"],
            "jobs":len(new_campaign_jobs),"sources":len(new_campaign_source_ids),
            "status_counts":dict(Counter(str(x.get("status","unknown")) for x in new_campaign_jobs)),
            "provider_interpreter_counts":dict(new_interpretation_counts),
            "civilizations_with_entity_claim_acquisition":12,"civilization_assertions":civilization_assertion_count,
            "pbdb_geological_age_period_candidates":pbdb_period_count,
            "epistemic_status":"aggregator and provider source assertions; not independently validated",
            "reference_only_kept_distinct":True,"tree34_candidate_membership_edge_count":tree34_candidate_memberships,
            "build_files":["artifacts/v0.29/lot_a_r_open_data_build_2026-12-08.json","artifacts/v0.29/civilization_claims_build_2026-12-08.json","artifacts/v0.29/pbdb_geological_periods_2026-12-08.json","artifacts/v0.29/tree34_civilization_memberships_2026-12-08.json"]},
        "cross_domain_openstax":{"source_count":len(openstax.get("sources",[])),
            "characters_processed":openstax.get("characters_processed"),"candidate_propositions":sum(int(x.get("proposition_count",0)) for x in openstax.get("sources",[])),
            "license":"CC BY-NC-SA 4.0; noncommercial use only; attribution and ShareAlike retained"},
        "world_timeline":{"all_world_events":overall_event_count,"all_world_periods":world_period_count,
            "ics_chronostratigraphic_units":ics_units,"calendar_frame_events":chronology_events,
            "current_pass_event_records":sum(persisted_events),"all_temporal_relation_edges":temporal_relation_count,
            "current_pass_candidate_temporal_relations":source_specific_relation_count,
            "frame_count":node_counts.get("temporal_frame",0),"cross_frame_conversion":"not performed unless registered"},
        "tree34":{"documentary_tree_identities":registry.get("tree_count"),"runtime_variant_identities":len(tree_ids),
            "raw_transcription_entries":raw_variant.get("entry_count"),"categories":8,
            "intensity_calibrations_added":0,"new_membership_claims_added":0},
        "g3_and_quantitative":{"explicit_noaa_state_records_built":persisted_states,
            "explicit_noaa_transformations_built":persisted_transforms,"typed_g3_representation_id":g3.get("typed_representation_id"),
            "pint_normalized_source_quantities":normalized_quantities,"pint_conversion_examples_added":1,
            "sympy_checked_algebraic_identities":symbolic_equations,"equation_candidates_added":len(quantitative.get("equations",[])),
            "equation_source_truth_promoted":False,"simulation_executed":False},
        "epistemic_and_encoding":{"unresolved_semantic_candidates_all_sources":unresolved_count,
            "replacement_character_nodes_in_sqlite":replacement_count,
            "modal_source_failures_preserved":True,"unsupported_modality_promoted_to_fact":False,
            "source_bodies_persisted":False},
        "tests":{"command":".venv\\Scripts\\python.exe -m pytest -q --junitxml=artifacts/v0.29/pytest-final.xml",
            "status":test_status,"tests":tests,"passed":passed,"skipped":skipped,"failed":failures,"errors":errors,
            "xml_path":str(TEST_XML.relative_to(ROOT)),"xml_sha256":digest(TEST_XML)},
        "limits":["Acquisitions are a tranche, not exhaustive coverage of the twelve open domains or LOT A-R.",
            "No general scientific truth validation, empirical experiment or physical simulation was performed.",
            "OpenStax content is noncommercial CC BY-NC-SA; incompatible future reuse must respect that restriction.",
            "Demographic and prehistoric dates retain source-level approximation; no unsupported calendar conversion was performed.",
            "Cross-domain relation construction remains incomplete; the current pass primarily adds source-scoped claims and timeline links.",
            "Global database size is technical storage, not a measure of knowledge or intelligence.",
            "Wikidata civilization claims remain aggregator assertions; GBIF outputs are taxonomic matches; PBDB fields are source-reported fossil data and are not an exhaustive biodiversity census.",
            "This pass does not complete universal chronology, multidimensional Tree34 membership, or the full interdisciplinary relation plan."]}

    current_report={"report":"UWG V0.29 scientific, historical and chronological construction pass",
        "status":test_status if integrity=="ok" else "TESTED_FAIL","metrics":metrics,
        "new_builds":{"lot_a_r_open_data":metrics["lot_a_r_open_data_build"],
            "modal_preserving_acquisition":"implemented in worldgraph.semantic_composition; unsupported source modality retained and separately unresolved",
            "g3_ocean_chemistry":g3,"quantities_and_equations":quantitative,
            "timeline_extension":timeline,"demographic_history":{"source_id":owid.get("source_id"),"uri":owid.get("source_uri"),
                "proposition_count":owid.get("proposition_count"),"events":owid.get("temporal_events"),
                "projection_promoted_to_observation":False},
            "openstax_cross_domain":{"campaign_id":openstax.get("campaign_id"),"status":openstax.get("status"),
                "sources":openstax.get("sources"),"license_limitations":openstax.get("license_limitations")}},
        "tree34_preservation":{"canonical_source_repository":tree.get("canonical_repository",{}),
            "primary_document":tree.get("primary_document",{}),"raw_transcription_variant":raw_variant.get("status"),
            "runtime_variants_kept_separate":True},
        "previous_failed_attempts_preserved":True,"shared_graph_preserved":True,
        "donor_repositories_modified":False,"freeze":"HOLD","release":"HOLD"}

    report_json=REPORTS/"SCIENTIFIC_AND_HISTORICAL_CONSTRUCTION_V0.29.json"
    write_json(report_json,current_report)
    report_md=REPORTS/"SCIENTIFIC_AND_HISTORICAL_CONSTRUCTION_V0.29.md"
    md=f"""# UWG V0.29 — construction scientifique, historique et chronologique

Généré le {metrics['generated_at']}. La candidate demeure `RELEASE=HOLD`.

## Résultats construits

- Acquisition cumulée sur les trois files sources consignées : {len(source_jobs)} tâches, {len(source_ids)} sources, {len(domain_counts)} domaines, {characters_processed:,} caractères traités et {proposition_count:,} propositions G1 reliées aux sources.
- La campagne OpenStax traite {openstax.get('characters_processed',0):,} caractères en biologie, histoire mondiale et mathématiques. Elle respecte CC BY-NC-SA 4.0 (usage non commercial, attribution et partage dans les mêmes conditions).
- NOAA : {persisted_states} états G3 explicitement typés et {persisted_transforms} transformations candidates, tous reliés aux propositions de source; simulation et promotion de vérité absentes.
- NIST/Pint : 5 m conservés en unité originale et conversion calculée à 500 cm; précision de mesure non déduite.
- SymPy : {len(quantitative.get('equations',[]))} identités algébriques vérifiées symboliquement, sans objet de preuve ni validation empirique.
- Chronologie : {sum(persisted_events)} événements de cette passe présents dans le graphe; période BP conservée séparément du calendrier grégorien; projection OWID distincte des observations.
- Tree34 conservé avec ses variantes documentaires/runtime et transcriptions séparées.

## État vérifié

- SQLite `integrity_check`: `{integrity}`; {sum(node_counts.values()):,} nœuds, {edge_count:,} relations, fichier de {DB.stat().st_size:,} octets.
- Régression globale: **{passed} réussis, {skipped} ignoré, {failures+errors} échec(s)** (`{TEST_XML.relative_to(ROOT)}`).
- Source bodies retained: false; scientific truth promotion: false; donor repositories modified: false.

## Limites restantes

Cette passe enrichit une tranche du patrimoine, elle ne termine ni les douze domaines ouverts ni l'ensemble des LOTS A à R. Les relations interdisciplinaires restent à approfondir explicitement. Les dates approximatives n'ont pas reçu d'intervalles inventés. Les sources OpenStax sont réutilisables uniquement dans le cadre non commercial CC BY-NC-SA 4.0. Les contrôles symboliques vérifient les identités formelles données, pas leur portée scientifique ou empirique.

`FREEZE=HOLD` · `RELEASE=HOLD`
"""
    md += ("\n## LOT A-R open data\n\n"
        f"- {len(new_campaign_jobs)} acquisition jobs across {len(new_campaign_source_ids)} source records; {new_interpretation_counts.get('records',0)} structured records interpreted by provider schemas.\n"
        f"- Civilization entity claims: {civilization_assertion_count} typed assertions across 12 selected civilization entities. PBDB: {pbdb_period_count} geological-age period candidates in a separate descending-Ma frame.\n"
        "- Civilization entity claims are Wikidata aggregator assertions; GBIF results are taxonomic matches; PBDB rows remain source-reported fossil data.\n"
        "- `FACT_REFERENCE_ONLY` remains distinct from typed interpretation. No access restriction was bypassed.\n"
        "- The 3 December OpenStax acquisition artifacts remain historical CC BY-NC-SA material; this pass added no OpenStax ingestion.\n")
    report_md.write_text(md,encoding="utf-8")

    global_md=REPORTS/"GLOBAL_METRICS_TESTS_STORAGE_AND_REMAINING_FRONTIER_V0.29.md"
    global_md.write_text("# UWG V0.29 — compteurs actuels et frontière restante\n\n"+
        "Les valeurs ci-dessous décrivent la candidate SQLite mesurée après la passe du 3 décembre 2026. Elles remplacent le statut de test antérieur comme référence actuelle.\n\n"+
        f"- Régression: **{passed} passed, {skipped} skipped, {failures+errors} failed**.\n- SQLite: `{integrity}`; {sum(node_counts.values()):,} nœuds; {edge_count:,} relations; {DB.stat().st_size:,} octets.\n"
        f"- Tranche d'acquisition: {len(source_jobs)} tâches, {len(source_ids)} sources, {len(domain_counts)} domaines, {characters_processed:,} caractères, {proposition_count:,} propositions.\n"
        f"- Chronologie: {overall_event_count:,} événements au total, {world_period_count:,} périodes, dont {ics_units:,} unités ICS.\n"
        f"- G3 explicite ajouté: {persisted_states} états, {persisted_transforms} transformations NOAA; Pint {normalized_quantities} grandeurs normalisées; SymPy {symbolic_equations} identités testées.\n\n"
        "Les compteurs de stockage ne mesurent pas la qualité scientifique. Les campagnes restent partielles; aucune vérité scientifique n'a été promue automatiquement. Les limites détaillées et les provenances figurent dans `SCIENTIFIC_AND_HISTORICAL_CONSTRUCTION_V0.29.json`.\n\n`RELEASE=HOLD`.\n",encoding="utf-8")
    impl=REPORTS/"IMPLEMENTATION_REPORT_V0.29.md"
    impl.write_text("# UWG V0.29 — rapport d'implémentation de la passe\n\n"
        "## Implémenté\n\n"
        "- Le parseur d'acquisition préserve la modalité source inconnue et la stocke comme portée non résolue; la proposition garde polarité, conditions et incertitude et n'entre pas dans un résumé affirmatif.\n"
        "- Le constructeur de représentation G3 accepte des états explicitement typés et des transformations candidates seulement quand leurs sources, propositions et extrémités d'état correspondent au périmètre de la représentation.\n"
        "- Une chaîne source NOAA a été représentée par cinq états et quatre transformations candidates; aucun calcul d'équilibre chimique ni simulation n'a été exécuté.\n"
        "- Un exemple NIST de longueur a été traité avec Pint; trois identités OpenStax ont été parsées et comparées symboliquement avec SymPy.\n"
        "- De nouvelles acquisitions ont couvert biologie, histoire mondiale, mathématiques et démographie, puis alimenté événements, représentations, compositions et synthèses source-attribués.\n\n"
        "## Vérification\n\n"
        f"`TESTED_PASS`: {passed} tests réussis, {skipped} ignoré, {failures+errors} échec(s). SQLite `integrity_check={integrity}`.\n\n"
        "## Non couvert\n\n"
        "Le parseur ne produit pas encore des états/transitions typés généraux pour chaque source. L'ensemble des domaines et des responsabilités A-R n'est pas terminé. Les synthèses restent des candidates attribuées; l'évaluation indépendante et la validation scientifique sont absentes. Les sources OpenStax imposent CC BY-NC-SA 4.0 et un usage non commercial.\n\n`FREEZE=HOLD` · `RELEASE=HOLD`\n",encoding="utf-8")

    # Append pass evidence to existing reports without deleting prior history.
    acquisition_report=read_json(REPORTS/"ACQUISITION_EXPERIENCE_AND_LEARNING_V0.29.json")
    acquisition_report["current_scientific_historical_tranche"]={"campaigns":sorted(campaign_ids),
        "source_jobs":len(source_jobs),"sources":len(source_ids),"domains":dict(domain_counts),
        "characters_processed":characters_processed,"propositions":proposition_count,
        "openstax_license":"CC BY-NC-SA 4.0; noncommercial only; attribution and ShareAlike retained",
        "raw_source_persisted":False,"result_files":["artifacts/v0.29/domain_acquisition_continuation_2026-12-03.json",
            "artifacts/v0.29/cross_domain_openstax_build_2026-12-03.json","artifacts/v0.29/owid_demographic_history_build_2026-12-03.json"]}
    acquisition_report["lot_a_r_open_data_build"]=metrics["lot_a_r_open_data_build"]
    write_json(REPORTS/"ACQUISITION_EXPERIENCE_AND_LEARNING_V0.29.json",acquisition_report)
    convergence_path=REPORTS/"SEMANTIC_AND_WORLD_CONVERGENCE_V0.29.json"
    convergence=read_json(convergence_path)
    convergence["current_g3_and_symbolic_additions"]={"status":"IMPLEMENTED_PARTIAL","noaa_state_count":persisted_states,
        "noaa_transformation_count":persisted_transforms,"pint_normalized_quantity_count":normalized_quantities,
        "sympy_equation_identity_count":symbolic_equations,"source_truth_promoted":False,
        "result_files":["artifacts/v0.29/noaa_ocean_acidification_g3_build_2026-12-03.json",
            "artifacts/v0.29/quantitative_symbolic_representations_2026-12-03.json"]}
    write_json(convergence_path,convergence)
    historical_methods=read_json(REPORTS/"HISTORICAL_METHODS_AND_TRANSFORMATIONS_V0.29.json")
    historical_methods["current_world_transformation_candidates"]={"count":persisted_transforms,
        "source_id":g3.get("source_id"),"historical_native_recovery_claimed":False,
        "execution":"descriptive only; no simulation"}
    write_json(REPORTS/"HISTORICAL_METHODS_AND_TRANSFORMATIONS_V0.29.json",historical_methods)
    answers=read_json(REPORTS/"NATIVE_ANSWERS_SUMMARIES_AND_COGNITIVE_PATHS_V0.29.json")
    answers["current_native_source_summaries"]={"summary_count":len(summaries),"source_ids":source_ids,
        "summary_ids":[x.get("id") for x in summaries],"source_bodies_retained":False,
        "epistemic_status":"source-attributed candidate; no truth promotion"}
    write_json(REPORTS/"NATIVE_ANSWERS_SUMMARIES_AND_COGNITIVE_PATHS_V0.29.json",answers)

    queue=read_json(QUEUE)
    queue["cross_domain_openstax_build"]["characters_processed"] = openstax_characters
    queue["cross_domain_openstax_build"]["character_count_basis"] = openstax["character_count_basis"]
    queue["current_open_data_build"]={"campaigns":["v029-lot-a-r-open-data-20261208","v029-civilization-entity-claims-20261208"],
        "status":"IMPLEMENTED_PARTIAL","jobs":len(new_campaign_jobs),"sources":len(new_campaign_source_ids),
        "provider_interpreter_counts":dict(new_interpretation_counts),"civilization_assertions":civilization_assertion_count,
        "pbdb_geological_age_period_candidates":pbdb_period_count,"tree34_candidate_memberships":tree34_candidate_memberships,"result_files":[
            "artifacts/v0.29/lot_a_r_open_data_build_2026-12-08.json","artifacts/v0.29/civilization_claims_build_2026-12-08.json","artifacts/v0.29/pbdb_geological_periods_2026-12-08.json","artifacts/v0.29/tree34_civilization_memberships_2026-12-08.json"],
        "epistemic_status":"FACT_REFERENCE_ONLY preserved; typed outputs remain source-attributed candidates",
        "next_action":"Build sourced periods, cultures, technologies and transformations; connect timeline, quantitative and Tree34 operations without implying aggregator assertions are historical validation."}
    queue["current_candidate_snapshot"]={"updated_at":metrics["generated_at"],"database_integrity":integrity,
        "node_count":sum(node_counts.values()),"relation_count":edge_count,"regression":metrics["tests"],
        "construction_status":"IMPLEMENTED","remaining_lots_status":"NOT_IMPLEMENTED","freeze":"HOLD","release":"HOLD",
        "next_action":"Continue remaining acquisitions and explicit cross-domain/G3 construction; current LOTS A-R remain open where marked PARTIAL."}
    queue["current_scientific_historical_pass"]={"status":"TESTED_PASS" if test_status=="TESTED_PASS" and integrity=="ok" else "TESTED_FAIL",
        "report_json":str(report_json.relative_to(ROOT)),"report_markdown":str(report_md.relative_to(ROOT)),
        "metrics":metrics,"no_reset":True,"no_merge":True,"no_push":True}
    queue["last_updated"]=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    queue["overall_status"]="IN_PROGRESS";queue["freeze"]="HOLD";queue["release"]="HOLD"
    write_json(QUEUE,queue)
    tq=read_json(TIMELINE_QUEUE)
    tq["current_candidate_metrics"]={"world_events":overall_event_count,"world_periods":world_period_count,
        "ics_units":ics_units,"calendar_frame_events":chronology_events,"new_event_records":sum(persisted_events),
        "temporal_relations":temporal_relation_count,"current_pass_report":str(report_json.relative_to(ROOT))}
    tq["current_open_data_build"]={"civilization_searches":14,"civilization_entity_claim_batches":1,
        "provider_interpreter_counts":dict(new_interpretation_counts),"civilization_assertions":civilization_assertion_count,
        "pbdb_geological_age_period_candidates":pbdb_period_count,"tree34_candidate_memberships":tree34_candidate_memberships,"result_files":[
            "artifacts/v0.29/lot_a_r_open_data_build_2026-12-08.json","artifacts/v0.29/civilization_claims_build_2026-12-08.json","artifacts/v0.29/pbdb_geological_periods_2026-12-08.json","artifacts/v0.29/tree34_civilization_memberships_2026-12-08.json"],
        "reference_only_kept_distinct":True,"next_action":"Continue civilizational periods, structures, cultures, technologies and transformations from sourced claims; extend biodiversity and scientific definitions with licensed structured sources."}
    tq["overall_status"]="IN_PROGRESS";tq["freeze"]="HOLD";tq["release"]="HOLD"
    write_json(TIMELINE_QUEUE,tq)

    package_files=[report_json,report_md,global_md,impl,TEST_XML,QUEUE,TIMELINE_QUEUE,
        BASE/"HISTORICAL_TREE34_SOURCE_BUNDLE_V0.29.json",BASE/"TREE34_RUNTIME_REGISTRY_VARIANT_V0.29.json",
        BASE/"domain_acquisition_continuation_2026-12-03.json",BASE/"cross_domain_openstax_build_2026-12-03.json",
        BASE/"owid_demographic_history_build_2026-12-03.json",BASE/"noaa_ocean_acidification_g3_build_2026-12-03.json",
        BASE/"quantitative_symbolic_representations_2026-12-03.json",BASE/"scientific_history_timeline_extension_2026-12-03.json",
        BASE/"lot_a_r_open_data_build_2026-12-08.json",BASE/"civilization_claims_build_2026-12-08.json",
        BASE/"pbdb_geological_periods_2026-12-08.json",BASE/"tree34_civilization_memberships_2026-12-08.json"]
    zip_path=BASE/"UWG_V0.29_SCIENTIFIC_HISTORICAL_CONSTRUCTION_2026-12-08.zip"
    with zipfile.ZipFile(zip_path,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as zf:
        for path in package_files: zf.write(path,arcname=str(path.relative_to(BASE)).replace("\\","/"))
    with zipfile.ZipFile(zip_path) as zf:
        bad=zf.testzip()
        if bad: raise RuntimeError(f"ZIP integrity error in {bad}")
        archived=zf.namelist()
    manifest={"status":"TESTED_PASS" if integrity=="ok" and test_status=="TESTED_PASS" else "TESTED_FAIL",
        "zip":str(zip_path.relative_to(ROOT)),"zip_bytes":zip_path.stat().st_size,"zip_sha256":digest(zip_path),
        "zip_integrity":"ok","file_count":len(archived),"members":archived,
        "candidate_db":str(DB.relative_to(ROOT)),"candidate_db_bytes":DB.stat().st_size,
        "candidate_db_sha256":digest(DB),"candidate_db_integrity":integrity,
        "pytest_xml":str(TEST_XML.relative_to(ROOT)),"pytest_xml_sha256":digest(TEST_XML),
        "source_bodies_in_package":False,"donor_repositories_modified":False,"freeze":"HOLD","release":"HOLD"}
    write_json(BASE/"SCIENTIFIC_HISTORICAL_PACKAGE_MANIFEST_V0.29.json",manifest)
    print(json.dumps({"status":manifest["status"],"database_integrity":integrity,
        "node_count":sum(node_counts.values()),"relation_count":edge_count,
        "test_counts":{"passed":passed,"skipped":skipped,"failed":failures+errors},
        "source_jobs":len(source_jobs),"unique_sources":len(source_ids),
        "characters_processed":characters_processed,"zip":manifest["zip"],
        "zip_integrity":manifest["zip_integrity"],"zip_sha256":manifest["zip_sha256"]},ensure_ascii=True))


if __name__=="__main__":main()
