from __future__ import annotations

from worldgraph.contracts import RelationRecord, stable_identifier
from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _setup(tmp_path):
    eng = RuntimeEngine(tmp_path / "uwg_v051_test.sqlite3")
    ctx = RuntimeContext(eng.store, "v051-test")
    return eng, ctx


def test_v051_registers_60_contracts_crossing_2000_milestone(tmp_path):
    eng, _ = _setup(tmp_path)
    descs = eng.registry.descriptors()
    v051 = [d for d in descs if d.get("version") == "0.51"]
    assert len(descs) >= 2016
    assert len(v051) == 60


def test_v051_relational_vertical_horizontal_and_multidim(tmp_path):
    eng, ctx = _setup(tmp_path)
    eng.store.put_node({"id": "c-a", "domain": "thermodynamics", "label": "Entropy Heat", "properties": ["state_function"], "source_id": "s-1"}, "concept")
    eng.store.put_node({"id": "ph-b", "domain": "thermodynamics", "label": "Heat Transfer", "mechanisms": ["conduction"], "source_id": "s-1"}, "phenomenon")
    eng.store.put_edge(RelationRecord(id=stable_identifier("e", "c-a", "ph-b"), subject_id="c-a", object_id="ph-b", participants=["c-a", "ph-b"], predicate="DESCRIBES", epistemic_status="source_attributed"))

    vert = eng.registry.invoke("consolidation.vertical_15slot.deepen_v051", ctx, {"record_id": "c-a", "depth": 1, "persist": True})
    assert "properties" in vert["populated_slots"]
    assert vert["invented_fields"] is False

    syn = eng.registry.invoke("consolidation.explanatory_synthesis.compose_v051", ctx, {"record_id": "c-a", "persist": True})
    assert syn["is_concatenation"] is False

    mech_cmp = eng.registry.invoke("consolidation.mechanism_effect.compare_v051", ctx, {"left_id": "c-a", "right_id": "ph-b"})
    assert mech_cmp["equivalence_claimed"] is False

    frac = eng.registry.invoke("fractal.recurrence_vs_tree.audit_v051", ctx, {"anchor_id": "c-a"})
    assert frac["is_demonstrated_fractal"] is False
    assert frac["ordinary_tree_only"] is True


def test_v051_derived_confrontation_and_resumable_queue(tmp_path):
    eng, ctx = _setup(tmp_path)
    eng.store.put_node({"id": "p-1", "domain": "physics", "polarity": "positive"}, "assertion")
    eng.store.put_node({"id": "p-2", "domain": "physics", "polarity": "negative"}, "assertion")

    der = eng.registry.invoke("derived.properties_relations.compose_v051", ctx, {"premise_ids": ["p-1"], "transformation": "abstraction", "persist": True})
    assert der["epistemic_tier"] == "derived_knowledge"
    assert der["truth_claimed"] is False

    conf = eng.registry.invoke("confrontation.definitions_models.compare_v051", ctx, {"record_ids": ["p-1", "p-2"]})
    assert len(conf["real_contradictions"]) == 1
    assert conf["auto_merged"] is False

    init = eng.registry.invoke("consolidation.queue.init_v051", ctx, {"queue_id": "q-test", "persist": True})
    assert init["total_slices"] == 6

    s1 = eng.registry.invoke("consolidation.queue.step_v051", ctx, {"queue_id": "q-test", "batch_size": 2, "persist": True})
    assert s1["processed_this_step"] == 2
    assert s1["remaining_slices"] == 4

    s2 = eng.registry.invoke("consolidation.queue.step_v051", ctx, {"queue_id": "q-test", "batch_size": 4, "persist": True})
    assert s2["status"] == "completed"
    assert s2["remaining_slices"] == 0
