from __future__ import annotations

from worldgraph.contracts import RelationRecord, stable_identifier
from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _setup(tmp_path):
    db_path = tmp_path / "uwg_v053_test.sqlite3"
    eng = RuntimeEngine(db_path)
    ctx = RuntimeContext(eng.store, "v053-test")
    return eng, ctx, db_path


def test_v053_registers_60_contracts_total_2151_plus(tmp_path):
    eng, _, _ = _setup(tmp_path)
    try:
        descs = eng.registry.descriptors()
        v053 = [d for d in descs if d.get("version") == "0.53"]
        assert len(descs) >= 2151
        assert len(v053) == 60
    finally:
        eng.close()


def test_v053_recursive_relations_meta_transforms_and_paths(tmp_path):
    eng, ctx, _ = _setup(tmp_path)
    try:
        eng.store.put_node({
            "id": "r53-a",
            "domain": "physics",
            "label": "Harmonic Spectral Flow",
            "properties": ["linear_operator"],
            "mechanisms": ["spectral_decomposition"],
            "invariants": ["energy_conservation"],
            "laws": ["parseval_identity"],
            "methods": ["fourier_transform"],
        }, "concept")
        eng.store.put_node({
            "id": "r53-b",
            "domain": "physics",
            "label": "Wave Dispersion",
            "properties": ["linear_operator"],
            "mechanisms": ["spectral_decomposition"],
            "invariants": ["energy_conservation"],
            "laws": ["parseval_identity"],
        }, "phenomenon")
        eng.store.put_node({
            "id": "r53-c",
            "domain": "mathematics",
            "label": "Fourier Plancherel",
            "mechanisms": ["spectral_decomposition"],
            "invariants": ["energy_conservation"],
        }, "knowledge")

        rel1 = eng.registry.invoke("relation.first_level.construct_v053", ctx, {
            "left_id": "r53-a",
            "right_id": "r53-b",
            "relation_category": "physical",
            "persist": True,
        })
        assert rel1["persisted"] is True
        assert rel1["lexical_only_rejected"] is True

        rel2 = eng.registry.invoke("relation.first_level.construct_v053", ctx, {
            "left_id": "r53-b",
            "right_id": "r53-c",
            "relation_category": "interdisciplinary",
            "persist": True,
        })
        assert rel2["persisted"] is True

        insp = eng.registry.invoke("relation.as_object.inspect_v053", ctx, {"relation_id": rel1["relation_id"]})
        assert insp["origin"] == "r53-a"
        assert insp["destination"] == "r53-b"

        meta = eng.registry.invoke("meta_relation.rich_classify.run_v053", ctx, {
            "relation_a": rel1["relation_id"],
            "relation_b": rel2["relation_id"],
            "persist": True,
        })
        assert "composable" in meta["classifications"]
        assert meta["reciprocity_is_symmetry"] is False
        assert meta["transitivity_assumed"] is False

        comp = eng.registry.invoke("meta_relation.open_depth_compose.v053", ctx, {
            "relation_ids": [rel1["relation_id"], rel2["relation_id"]],
            "rule_name": "spectral_chain_rule",
            "budget": 10,
        })
        assert comp["composed"] is True
        assert comp["transitivity_assumed"] is False

        rtr = eng.registry.invoke("relation_transform.apply.v053", ctx, {
            "relation_id": rel1["relation_id"],
            "transform_type": "scale",
            "target_value": "macro",
        })
        assert rtr["metadata_only_rejected"] is True
        assert "energy_conservation" in rtr["conserved"]

        prop = eng.registry.invoke("propagation.recursive_waves.run_v053", ctx, {
            "seed_relation_ids": [rel1["relation_id"]],
            "max_waves": 2,
            "budget_per_wave": 10,
            "persist": True,
        })
        assert prop["compositions_found"] >= 1
        assert prop["paths_unlocked"] >= 1

        fpath = eng.registry.invoke("path.full_record_build.v053", ctx, {
            "source_id": "r53-a",
            "target_id": "r53-c",
            "max_depth": 3,
            "persist": True,
        })
        assert fpath["persisted"] is True
        assert fpath["topological_is_logical"] is False
    finally:
        eng.close()


def test_v053_derived_g123_confrontation_campaign_and_restart(tmp_path):
    eng, ctx, db_path = _setup(tmp_path)
    try:
        eng.store.put_node({
            "id": "d53-1",
            "domain": "cosmology",
            "properties": ["expanding"],
            "mechanisms": ["metric_expansion"],
            "polarity": "positive",
        }, "assertion")
        eng.store.put_node({
            "id": "d53-2",
            "domain": "cosmology",
            "properties": ["static"],
            "mechanisms": ["tired_light"],
            "polarity": "negative",
        }, "assertion")

        drv = eng.registry.invoke("derived.compose_and_execute.v053", ctx, {
            "premise_ids": ["d53-1"],
            "operation_type": "property_composition",
            "rule_name": "cosmology_rule",
            "conditions": ["homogeneity"],
            "persist": True,
        })
        assert drv["operation_executed"] is True
        assert "expanding" in drv["result_payload"]["composed_properties"]

        conf = eng.registry.invoke("confrontation.multi_context.compare_v053", ctx, {
            "record_ids": ["d53-1", "d53-2"],
            "persist": True,
        })
        assert len(conf["contradictions"]) == 1
        assert conf["auto_merged"] is False

        q_init = eng.registry.invoke("propagation.campaign_queue.resume_or_init_v053", ctx, {
            "queue_name": "test_v053_q",
            "batch_size": 50,
            "scan_limit": 200,
        })
        qid = q_init["queue_id"]
        step = eng.registry.invoke("propagation.campaign_wave.step_v053", ctx, {
            "queue_id": qid,
            "waves": 1,
            "batch_size": 50,
        })
        assert step["swept"] >= 2

        gov = eng.registry.invoke("governance.v053_invariants.verify_v053", ctx, {})
        assert gov["all_passed"] is True
    finally:
        eng.close()

    eng2 = RuntimeEngine(db_path)
    try:
        ctx2 = RuntimeContext(eng2.store, "v053-reopen")
        react = eng2.registry.invoke("propagation.campaign_queue.reactivate_after_restart_v053", ctx2, {"queue_id": qid})
        assert react["reactivated"] is True
        assert react["waves_completed"] == 1

        ver = eng2.registry.invoke("capitalization.v053_restart.verify_v053", ctx2, {
            "db_path": str(db_path),
            "expected_ids": [qid, "d53-1", "d53-2"],
        })
        assert ver["passed"] is True
        assert ver["verified_count"] == 3
    finally:
        eng2.close()
