from __future__ import annotations

import json
from pathlib import Path

from worldgraph.runtime import RuntimeEngine, RuntimeContext


ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "artifacts/v0.31/uwg_v031_candidate.sqlite3"
OUT = ROOT / "artifacts/v0.31"

ARTICLES = [
    ("PMC10104237", "Thermodynamically consistent determination of free energies and rates in kinetic cycle models", "biophysics and thermodynamics"),
    ("PMC9586113", "Computer vision supports primary access to meat by early Homo 1.84 million years ago", "human evolution and archaeology"),
    ("PMC11981921", "Humans in Africa’s wet tropical forests 150 thousand years ago", "human evolution and palaeoecology"),
    ("PMC12134251", "Navigating ecosystem services trade-offs: a global comprehensive review", "ecology and environmental science"),
    ("PMC13522536", "Marine biodiversity and Phanerozoic change", "biodiversity and palaeontology"),
    ("PMC12749314", "A 500-year paleoclimate record", "palaeoclimate and earth science"),
    ("PMC10575924", "Paleoclimate evidence and future climate simulations", "climate science"),
    ("PMC13467184", "Mathematical and computational models of biochemical reactions and cell signaling", "systems biology"),
    ("PMC13514465", "Planetary geochemical metabolism: a thermodynamic model", "planetary science and geochemistry"),
    ("PMC3117730", "Thermodynamically consistent model calibration in chemical kinetics", "chemical kinetics and mathematical modelling"),
]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    engine = RuntimeEngine(DB)
    engine.source_registry.register(
        "www.ebi.ac.uk", domains=["life sciences", "physics", "climate", "human history", "geoscience"],
        requests_per_minute=24, license="Europe PMC API; article-specific license checked per campaign item",
        terms_url="https://dev.europepmc.org/Copyright",
        attribution="Attribute article authors/publisher and preserve the article DOI/PMCID and individual CC license.",
        provider="Europe PMC", source_role="secondary", independence_group="Europe PMC",
    )
    engine.source_registry.register(
        "science.nasa.gov", domains=["cosmology", "astronomy", "planetary science"],
        requests_per_minute=12, license="US government text public-domain claim; page-level third-party media excluded",
        terms_url="https://www.nasa.gov/nasa-brand-center/images-and-media/",
        attribution="NASA; page text only, third-party media excluded.", provider="NASA", source_role="primary",
        independence_group="NASA",
    )
    engine.source_registry.register(
        "pubs.usgs.gov", domains=["geology", "geochronology", "earth history"],
        requests_per_minute=12, license="US government publication public-domain claim, publication-level notice retained",
        terms_url="https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits",
        attribution="U.S. Geological Survey publication; retain its citation and notice.", provider="USGS", source_role="primary",
        independence_group="USGS",
    )
    engine.allowed_hosts = engine.source_registry.hosts()
    ctx = RuntimeContext(engine.store, "uwg-v031-substantive-pass", metadata={
        "allowed_hosts": engine.allowed_hosts, "source_registry": engine.source_registry,
        "allowed_file_roots": engine.allowed_file_roots,
        "semantic_model_client": engine.semantic_model_client,
    })
    items = []
    for pmcid, title, domain in ARTICLES:
        items.append({
            "url": f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML",
            "title": title, "domain": domain, "license_status": "open_license_identified",
            "acquisition_compatible": True, "ai_ingestion_restriction": False,
            "redistribution_status": "per_article_CC_BY_only; verify embedded license before reuse",
            "source_policy": {"per_article_license_required": True, "fulltext_persistence": False,
                              "expected_license_family": "CC BY", "provider": "Europe PMC"},
        })
    items.extend([
        {"url": "https://science.nasa.gov/astrophysics/programs/physics-of-the-cosmos/big-bang-and-the-evolution-of-the-universe/",
         "title": "Big Bang and evolution of the universe", "domain": "cosmology and universal chronology",
         "license_status": "public_domain_claimed", "acquisition_compatible": True,
         "ai_ingestion_restriction": False, "redistribution_status": "text only; evaluate page notice"},
        {"url": "https://pubs.usgs.gov/gip/141/index.html", "title": "Geologic Time: The Story of a Changing Earth",
         "domain": "geological history and geochronology", "license_status": "public_domain_claimed",
         "acquisition_compatible": True, "ai_ingestion_restriction": False,
         "redistribution_status": "government publication; preserve USGS notice"},
    ])
    campaign_id = "uwg.v031.massive.open-science.multidomain.retry1"
    created = engine.registry.invoke("scientific_campaign.create", ctx, {"campaign_id": campaign_id, "items": items})
    result = engine.registry.invoke("scientific_campaign.run", ctx,
                                    {"campaign_id": campaign_id, "limit": len(items), "max_characters": 100000})
    status = engine.registry.invoke("scientific_campaign.status", ctx, {"campaign_id": campaign_id})

    # Exercise the generic native model/calculation/simulation path against a
    # source actually retrieved by the campaign. Do not equate this with model
    # validation; it's a provenance and execution capability exercise.
    source_ids = [entry.get("source_id") for entry in result.get("results", []) if entry.get("source_id")]
    exercise = {"status": "NOT_RUN", "reason": "no source acquired"}
    if source_ids:
        source_id = source_ids[0]
        model = engine.registry.invoke("scientific.model.register_v031", ctx, {
            "source_id": source_id, "title": "Source-linked generic kinetic rate model exercise",
            "domain": "chemical kinetics", "model_kind": "ordinary_differential_equation",
            "equations": [{"expression": "k*x", "label": "first-order rate expression",
                           "source_locator": "V0.31 capability exercise; declared candidate, not quoted equation",
                           "output_unit": "1/second"}],
            "variables": [{"symbol": "x", "label": "State variable x", "unit": "dimensionless",
                           "definition": "Synthetic state variable for testing the registered calculation/simulation path.",
                           "source_locator": "V0.31 capability exercise"}],
            "parameters": [{"symbol": "k", "value": -0.5, "unit": "1/second",
                            "source_locator": "V0.31 capability exercise", "label": "Synthetic decay coefficient"}],
            "conditions": ["synthetic exercise only", "constant rate coefficient", "not an empirical fit"],
        })
        equation_id = model["equation_ids"][0]
        calc = engine.registry.invoke("scientific.calculation.evaluate_v031", ctx, {
            "expression_id": equation_id, "values": {"k": {"value": -0.5, "unit": "1/second"},
                                                         "x": {"value": 4, "unit": "dimensionless"}},
            "output_unit": "1/second", "target_unit": "1/second"})
        sim = engine.registry.invoke("scientific.simulation.integrate_euler_v031", ctx, {
            "model_id": model["model_id"], "derivative_expression": "k*x", "state_variable": "x",
            "parameters": {"k": {"value": -0.5, "unit": "1/second"}},
            "initial_value": 4, "start_time": 0, "end_time": 2, "time_step": 0.1,
            "time_unit": "second", "state_unit": "dimensionless", "rate_parameter_unit": "1/second",
            "synthetic_scenario": True})
        try:
            engine.registry.invoke("scientific.observation.record_v031", ctx, {
                "source_id": source_id, "locator": "V0.31 capability exercise; no scientific datum asserted",
                "observation_type": "capability_fixture", "attributes": {"value": "synthetic test marker"},
                "value_role": "synthetic capability exercise; not a scientific observation"})
            observation_guard = "FAIL_OPEN"
        except ValueError:
            observation_guard = "PASS_REJECTED_SYNTHETIC_AS_OBSERVATION"
        exercise = {"status": "EXERCISED", "model": model, "calculation": calc,
                    "simulation": {"id": sim["id"], "status": sim["status"], "step_count": sim["step_count"],
                                   "trajectory_points": len(sim["trajectory"])},
                    "observation_guard": observation_guard,
                    "note": "Synthetic capability exercise; no empirical scientific claim or fake observation persisted."}
    report = {"version": "V0.31", "campaign_creation": created, "campaign_run": result,
              "campaign_status": status, "science_pipeline_exercise": exercise,
              "source_policy": {"Europe PMC": "individual article license required; raw full text transient only",
                                "NASA": "text-only source; page-specific terms and third-party media excluded",
                                "USGS": "retain government publication attribution and notice"}}
    (OUT / "V0.31_SUBSTANTIVE_BUILD.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    engine.close()
    print(json.dumps({"campaign": result.get("status"), "source_jobs": len(items),
                      "results": result.get("results", []), "exercise": exercise.get("status")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
