"""tests/monde/test_monde_world_bridge.py — Tests du pont Monde-Obsidia."""
from __future__ import annotations

import pytest
from brody.monde.world_bridge import MondeWorldBridge


def test_monde_multiconcept_relation_resolution():
    bridge = MondeWorldBridge()
    res = bridge.query_multiconcept_relation(["OS_TRAD", "REVERSE_OS", "IR"])

    assert res["schema"] == "OBSIDIA_WORLD_RELATION_RESULT_V0"
    assert res["matched_edges_count"] >= 2
    assert res["governance"]["authority"] == "NONE"
    assert res["governance"]["decisionAuthority"] == "KX108_ONLY"

    kinds = [e["kind"] for e in res["edges"]]
    assert "TRANSDUCES_TO" in kinds
    assert "PROJECTED_BY" in kinds


def test_monde_dynamic_engine_selection_cascade():
    bridge = MondeWorldBridge()

    # 1. Requête identité -> Niveau 0
    sel_0 = bridge.select_engine_for_request("Bonjour, quel est ton rôle ?")
    assert sel_0["level"] == "LEVEL_0_NO_MODEL"
    assert sel_0["status"] == "OBSERVED_SOURCE"
    assert sel_0["qwen_required"] is False

    # 2. Requête calcul -> Niveau 1 arithmétique
    sel_1 = bridge.select_engine_for_request("Calcule 42 * 18")
    assert sel_1["level"] == "LEVEL_1_BRODY_NATIVE"
    assert "arithmetic_engine" in sel_1["selected_engine"]
    assert sel_1["qwen_required"] is False

    # 3. Requête éditoriale -> Niveau 1 studio
    sel_edit = bridge.select_engine_for_request("Rédige un article sur la souveraineté")
    assert sel_edit["level"] == "LEVEL_1_BRODY_NATIVE"
    assert "studio_e11" in sel_edit["selected_engine"]

    # 4. Requête générale inconnue -> Niveau 2 mémoire avec repli conditionnel
    sel_gen = bridge.select_engine_for_request("Explique la dynamique des anneaux de Saturne")
    assert sel_gen["level"] == "LEVEL_2_MEMORY_LOOKUP"
    assert "fallback_engine" in sel_gen
    assert sel_gen["qwen_required"] is False
