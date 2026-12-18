from __future__ import annotations

from worldgraph.contracts import RelationRecord, stable_identifier
from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _setup(tmp_path):
    db_path = tmp_path / "uwg_v052_test.sqlite3"
    eng = RuntimeEngine(db_path)
    ctx = RuntimeContext(eng.store, "v052-test")
    return eng, ctx, db_path


def test_v052_registers_75_contracts_total_2091_plus(tmp_path):
    eng, _, _ = _setup(tmp_path)
    try:
        descs = eng.registry.descriptors()
        v052 = [d for d in descs if d.get("version") == "0.52"]
        assert len(descs) >= 2091
        assert len(v052) == 75
    finally:
        eng.close()


def test_v052_batch_sweep_relations_and_guards(tmp_path):
    eng, ctx, _ = _setup(tmp_path)
    try:
        eng.store.put_node({"id": "c-52-a", "domain": "physics", "label": "Navier Stokes Vorticity", "properties": ["rotational"], "source_id": "src-52"}, "concept")
        eng.store.put_node({"id": "c-52-b", "domain": "physics", "label": "Energy Cascade", "mechanisms": ["turbulent_transfer"], "source_id": "src-52"}, "phenomenon")
        eng.store.put_node({"id": "c-52-c", "domain": "physics", "label": "Dissipation Scale", "laws": ["kolmogorov_scale"], "source_id": "src-52"}, "law")

        e1 = RelationRecord(
            id=stable_identifier("e52", "c-52-a", "c-52-b"),
            subject_id="c-52-a",
            object_id="c-52-b",
            participants=["c-52-a", "c-52-b"],
            predicate="DRIVES",
            epistemic_status="source_attributed",
            context={"domain": "physics", "source_id": "src-52"},
        )
        e2 = RelationRecord(
            id=stable_identifier("e52", "c-52-b", "c-52-c"),
            subject_id="c-52-b",
            object_id="c-52-c",
            participants=["c-52-b", "c-52-c"],
            predicate="TERMINATES_AT",
            epistemic_status="source_attributed",
            context={"domain": "physics", "source_id": "src-52"},
        )
        e3 = RelationRecord(
            id=stable_identifier("e52", "c-52-b", "c-52-a"),
            subject_id="c-52-b",
            object_id="c-52-a",
            participants=["c-52-b", "c-52-a"],
            predicate="FEEDS_BACK",
            epistemic_status="source_attributed",
            context={"domain": "physics", "source_id": "src-52"},
        )
        eng.store.put_edge(e1)
        eng.store.put_edge(e2)
        eng.store.put_edge(e3)

        sweep = eng.registry.invoke("scale.patrimony_batch.sweep_v052", ctx, {"batch_size": 50, "offset": 0, "exclude_technical": False})
        assert sweep["swept_count"] >= 3

        meta = eng.registry.invoke("meta_relation.pair_analyze.run_v052", ctx, {"anchor_id": "c-52-b", "edge_limit": 20, "persist": True})
        assert meta["edges_inspected"] >= 2
        assert meta["composable_count"] >= 1

        guard = eng.registry.invoke("scale.indirect_to_direct.guard_v052", ctx, {
            "has_transformation_rule": False,
            "path_length": 2,
        })
        assert guard["promotion_allowed"] is False

        cycle = eng.registry.invoke("path.legitimate_cycle_vs_circularity.audit_v052", ctx, {
            "anchor_ids": ["c-52-a"],
            "depth": 2,
            "edge_budget": 30,
        })
        assert cycle["clean_epistemic"] is True
        assert cycle["epistemic_circularities"] == []
    finally:
        eng.close()


def test_v052_derived_confrontation_wave_queue_and_restart(tmp_path):
    eng, ctx, db_path = _setup(tmp_path)
    try:
        eng.store.put_node({"id": "h-left", "domain": "cosmology", "assertion": "Model A rate", "polarity": "positive", "source_id": "s-1"}, "assertion")
        eng.store.put_node({"id": "h-right", "domain": "cosmology", "assertion": "Model B rate", "polarity": "negative", "source_id": "s-2"}, "assertion")

        drv = eng.registry.invoke("derived.compose_and_preserve.run_v052", ctx, {
            "premise_ids": ["h-left"],
            "conditions": ["low_redshift"],
            "method_id": "comparison",
            "transformation_rule": "linear_projection",
            "epistemic_tier": "derived_knowledge",
            "persist": True,
        })
        assert drv["epistemic_tier"] == "derived_knowledge"
        assert drv["auto_promoted_to_fact"] is False

        conf = eng.registry.invoke("confrontation.disagreements_preserve.run_v052", ctx, {
            "record_ids": ["h-left", "h-right"],
            "persist": True,
        })
        assert conf["auto_merged"] is False
        assert conf["confrontation_edges"] == 1

        q_init = eng.registry.invoke("consolidation.wave_queue.init_v052", ctx, {
            "wave_name": "test_wave",
            "batch_size": 20,
            "scan_limit": 100,
        })
        qid = q_init["queue_id"]
        assert q_init["total_pending"] >= 2

        q_step = eng.registry.invoke("consolidation.wave_queue.step_v052", ctx, {
            "queue_id": qid,
            "batch_size": 10,
            "execute_relations": True,
        })
        assert q_step["processed_count"] >= 1
        assert q_step["wave_index"] == 1

        gov = eng.registry.invoke("governance.v052_invariants.verify_v052", ctx, {})
        assert gov["invariants_passed"] is True
    finally:
        eng.close()

    # Real close + reopen runtime verification
    eng2 = RuntimeEngine(db_path)
    try:
        ctx2 = RuntimeContext(eng2.store, "v052-reopen")
        react = eng2.registry.invoke("consolidation.wave_queue.reactivate_v052", ctx2, {"queue_id": qid})
        assert react["reactivated"] is True
        assert react["processed_total"] >= 1
        assert react["last_wave"] == 1

        ver = eng2.registry.invoke("capitalization.wave_restart.verify_v052", ctx2, {
            "db_path": str(db_path),
            "expected_ids": [qid, "h-left", "h-right"],
        })
        assert ver["verified_count"] == 3
        assert ver["missing_ids"] == []
    finally:
        eng2.close()


def test_v052_complement_structural_deepening(tmp_path):
    eng, ctx, _ = _setup(tmp_path)
    try:
        eng.store.put_node({
            "id": "deep-a",
            "domain": "fluid_mechanics",
            "label": "Vortex Stretching",
            "properties": ["non_linear", "three_dimensional"],
            "mechanisms": ["enstrophy_amplification"],
            "invariants": ["kelvin_circulation"],
            "source_id": "src-doc-1",
            "url": "https://example.org/fluid",
            "is_valid": True,
        }, "concept")
        eng.store.put_node({
            "id": "deep-b",
            "domain": "fluid_mechanics",
            "label": "Turbulent Cascade",
            "properties": ["non_linear"],
            "mechanisms": ["enstrophy_amplification"],
            "invariants": ["kelvin_circulation"],
            "source_id": "src-doc-2",
        }, "phenomenon")

        sep = eng.registry.invoke("content.knowledge_vs_metadata.separate_v052", ctx, {"record_id": "deep-a"})
        assert "url" in sep["rejected_non_scientific_keys"]
        assert "is_valid" in sep["rejected_non_scientific_keys"]
        assert "mechanisms" in sep["knowledge_content"]

        rel = eng.registry.invoke("relation.substantial_construct.v052", ctx, {"left_id": "deep-a", "right_id": "deep-b", "persist": True})
        assert rel["provenance_only_rejected"] is True
        assert rel["persisted"] is True
        assert "shared_mechanisms" in rel["justification_basis"]

        path_res = eng.registry.invoke("path.complete_explicit.build_v052", ctx, {"source_id": "deep-a", "target_id": "deep-b", "max_depth": 2})
        assert path_res["topological_reachable"] is True
        assert path_res["paths"][0]["edges"][0]["edge_id"] == rel["relation_id"]

        dim = eng.registry.invoke("dimension.content_transform.execute_v052", ctx, {"record_id": "deep-a", "target_dimension": "scale", "target_value": "macro"})
        assert dim["field_name_only_rejected"] is True
        assert "kelvin_circulation" in dim["true_invariants"]

        own = eng.registry.invoke("concept.fragment_ownership_verify.v052", ctx, {"concept_id": "deep-a", "candidate_ids": ["deep-b"]})
        assert "deep-b" in own["rejected_neighbor_fragments"]

        conv = eng.registry.invoke("convergence.structural_extract_compare.v052", ctx, {"left_id": "deep-a", "right_id": "deep-b"})
        assert conv["analogy_is_proof"] is False
        assert "mechanisms" in conv["aligned_axes"]

        drv = eng.registry.invoke("derived.execute_transformation.run_v052", ctx, {
            "premise_ids": ["deep-a", "deep-b"],
            "transformation_type": "invariant_extraction",
            "conditions": ["inviscid_limit"],
            "persist": True,
        })
        assert drv["transformation_executed"] is True
        assert "kelvin_circulation" in drv["result_payload"]["extracted_invariants"]

        audit = eng.registry.invoke("governance.deepening_v052_audit.v052", ctx, {})
        assert audit["all_passed"] is True
    finally:
        eng.close()
