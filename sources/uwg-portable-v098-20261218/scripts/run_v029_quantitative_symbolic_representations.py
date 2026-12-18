"""Add traceable unit and symbolic representations using available libraries."""
from __future__ import annotations

import json
from pathlib import Path
import pint
import sympy as sp

from worldgraph import RuntimeEngine
from worldgraph.contracts import RelationRecord, RevisionRecord, stable_identifier

ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/"artifacts/v0.29/uwg_v029_candidate.sqlite3"
OUT=ROOT/"artifacts/v0.29/quantitative_symbolic_representations_2026-12-03.json"
QUEUE=ROOT/"artifacts/v0.29/HISTORICAL_ADAPTATION_QUEUE_V0.29.json"
NIST_SOURCE="8579a8ab-d510-55fc-94b7-0c3ad4361e8d"
OPENSTAX_SOURCE="36bb47eb-1df0-52d2-a673-12f9670337d1"
NIST_PROP="a67dc7ef-8aee-5aa6-9b94-c63e459dd8e9"


def run():
    engine=RuntimeEngine(str(DB))
    try:
        if not engine.store.get_node(NIST_SOURCE) or not engine.store.get_node(OPENSTAX_SOURCE):
            raise RuntimeError("The selected acquired sources are unavailable")
        source_prop=engine.store.get_node(NIST_PROP)
        if not source_prop or source_prop.get("source_id")!=NIST_SOURCE:
            raise RuntimeError("NIST 5 m source proposition is unavailable")
        ureg=pint.UnitRegistry()
        quantity=5*ureg.meter
        converted=quantity.to("centimeter")
        if converted.magnitude != 500:
            raise RuntimeError("Pint returned an unexpected length conversion")
        quantity_id=stable_identifier("uwg.v029.source-measurement",NIST_SOURCE,NIST_PROP,"5 m")
        quantity_record={"id":quantity_id,"record_type":"physical_quantity_observation_candidate",
            "label":"NIST worked-example cable length as stated", "domain":"physics_and_metrology",
            "quantity_kind":"length", "original_value_text":"5 m", "original_value":5,
            "original_unit":"m", "normalized_value":5, "normalized_unit":"meter",
            "dimension":"[length]", "conversion":{"tool":"Pint","tool_version":pint.__version__,
                "target_value":500,"target_unit":"centimeter","conversion_factor":100,
                "conversion_expression":"5 m × 100 cm/m = 500 cm","conversion_checked":True},
            "measurement_uncertainty":None,"reporting_precision":"not_established_from_source_example",
            "measurement_conditions":[],"reference_frame":None,
            "provenance_ids":[NIST_SOURCE],"source_proposition_ids":[NIST_PROP],
            "source_locator":"Example: an engineer designs a new 5 m computer cable and must show length in centimeters in an owner-manual diagram",
            "epistemic_status":"source_value_with_computed_unit_conversion",
            "context":{"source_value_preserved":True,"unit_compatibility_checked":True,
                "conversion_method":"Pint dimensional conversion","significant_digits_not_inferred":True,
                "scientific_measurement_verified":False}}
        engine.store.put_node(quantity_record,"physical_quantity")
        engine.store.put_edge(RelationRecord(id=stable_identifier("uwg.v029.quantity-source",quantity_id,NIST_SOURCE),
            subject_id=quantity_id,object_id=NIST_SOURCE,participants=[quantity_id,NIST_SOURCE],
            predicate="ATTRIBUTED_TO_SOURCE",semantic={"dimension":"[length]"},epistemic_status="asserted_in_source",
            uncertainty=.1,provenance_ids=[NIST_SOURCE],evidence_ids=[NIST_PROP],
            context={"source_value_preserved":True,"computed_conversion_not_in_source":True}))

        a,b,c=sp.symbols("a b c",commutative=True)
        formulas=[
            ("Commutative addition","a + b","b + a","OpenStax Algebra and Trigonometry 2e, section 1.1 Real Numbers, Commutative Properties"),
            ("Associative addition","a + (b + c)","(a + b) + c","OpenStax Algebra and Trigonometry 2e, section 1.1 Real Numbers, Associative Properties"),
            ("Distributive multiplication over addition","a * (b + c)","a * b + a * c","OpenStax Algebra and Trigonometry 2e, section 1.1 Real Numbers, properties of real numbers"),
        ]
        equations=[]
        for label,lhs_text,rhs_text,locator in formulas:
            lhs,rhs=sp.sympify(lhs_text),sp.sympify(rhs_text)
            difference=sp.simplify(lhs-rhs)
            verified=difference==0
            # Keep the first candidate IDs stable across the corrected display
            # expressions; revisions preserve the original canonicalized text.
            eq_id=stable_identifier("uwg.v029.symbolic-equation",OPENSTAX_SOURCE,label,str(lhs),str(rhs))
            record={"id":eq_id,"record_type":"mathematical_expression","label":label,
                "domain":"mathematics","expression_text":f"{lhs_text} = {rhs_text}",
                "left_expression":lhs_text,"right_expression":rhs_text,
                "symbolic_system":"SymPy","symbolic_system_version":sp.__version__,
                "variables":[str(x) for x in sorted((lhs.free_symbols|rhs.free_symbols),key=str)],
                "assumptions":{"commutative_symbols":True},"source_ids":[OPENSTAX_SOURCE],
                "source_locator":locator,"epistemic_status":"source_attributed_mathematical_identity_candidate",
                "validation":{"syntax_parsed":True,"symbolic_difference":sp.sstr(difference),
                    "symbolic_equivalence_checked":bool(verified),"scientific_empirical_validation":False,
                    "proof_object_generated":False},
                "context":{"noncommercial_use_only":True,"license":"CC BY-NC-SA 4.0",
                    "attribution":"OpenStax, Algebra and Trigonometry 2e, section 1.1",
                    "source_text_persisted":False,"expression_representation_only":True}}
            if not verified: raise RuntimeError(f"SymPy identity check failed for {label}")
            previous=engine.store.get_node(eq_id)
            if previous and previous != record:
                record["revision"]=int(previous.get("revision",1))+1
                engine.store.save_revision(RevisionRecord(record_id=eq_id,previous=previous,revised=record,
                    reason="Restore source-form equation notation while preserving the original symbolic identity",
                    actor="worldgraph_symbolic_representation_update"))
            engine.store.put_node(record,"mathematical_expression")
            engine.store.put_edge(RelationRecord(id=stable_identifier("uwg.v029.equation-source",eq_id,OPENSTAX_SOURCE),
                subject_id=eq_id,object_id=OPENSTAX_SOURCE,participants=[eq_id,OPENSTAX_SOURCE],
                predicate="ATTRIBUTED_MATHEMATICAL_EXPRESSION",symbolic={"system":"SymPy"},
                epistemic_status="candidate",uncertainty=.15,provenance_ids=[OPENSTAX_SOURCE],
                context={"source_locator":locator,"symbolic_identity_checked":bool(verified),"theorem_proof_claimed":False}))
            equations.append({"id":eq_id,"label":label,"expression_text":record["expression_text"],
                "sympy_result":record["validation"],"source_locator":locator})

        out={"status":"BUILT_CANDIDATE","quantity_record_id":quantity_id,
            "input":"5 m","normalized":{"value":5,"unit":"meter","dimension":"[length]"},
            "computed_conversion":{"value":500,"unit":"centimeter","factor":100,"tool":"Pint","version":pint.__version__},
            "measurement_precision":"not established; input text preserved","equations":equations,
            "equation_count":len(equations),"symbolic_tool":"SymPy","symbolic_tool_version":sp.__version__,
            "scientific_truth_promoted":False,"source_text_persisted":False,
            "limitations":["Pint normalizes the source-stated length but does not infer a measurement uncertainty.",
                "SymPy checks algebraic equivalence for symbolic expressions; this is not an empirical validation or generated proof object.",
                "OpenStax CC BY-NC-SA 4.0 attribution and noncommercial restriction are retained."]}
        OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        queue=json.loads(QUEUE.read_text(encoding="utf-8-sig"))
        queue["quantitative_symbolic_representation"]={"status":out["status"],"result_file":str(OUT.relative_to(ROOT)),
            "physical_quantity_count":1,"computed_unit_conversions":1,"symbolic_equation_count":len(equations),
            "pint_version":pint.__version__,"sympy_version":sp.__version__,"source_value_preserved":True}
        queue["overall_status"]="IN_PROGRESS";queue["freeze"]="HOLD";queue["release"]="HOLD"
        QUEUE.write_text(json.dumps(queue,ensure_ascii=False,indent=2)+"\n",encoding="utf-8-sig")
        print(json.dumps({"status":out["status"],"quantity_id":quantity_id,"conversion":"5 m = 500 cm",
            "equations":[x["expression_text"] for x in equations],"result_file":str(OUT.relative_to(ROOT))},ensure_ascii=False))
    finally: engine.close()


if __name__=="__main__":run()
