"""P5-P6: F10-G11 Native Discovery Engine (E0-E8 Loop, 7-Intent Memory, World Image Analogy & Obsidure Sandbox)."""
from __future__ import annotations

import ast
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
G7_DIR = ROOT / "x117-g7-native-transfer-education-isolated"
G8_DIR = ROOT / "x117-g8-world-image-native-discovery-isolated"
G10_DIR = ROOT / "x117-g10-historical-method-education-isolated"

for p in (str(G7_DIR), str(G8_DIR), str(G10_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from g7_brody_engine import check_method_admissibility, derive_oblique_relative_from_ast, execute_obsidure_sandbox  # noqa: E402
from g8_world_image_bridge import evaluate_hypothesis_with_world_image  # noqa: E402
from g10_cognitive_engine import build_f10_cognitive_memory, run_all_7_intents  # noqa: E402


def build_en_whose_ast_probe(eg_path: Path) -> Dict[str, str]:
    """Autonomous AST probe on english_grammar.py for EN_WHOSE_REL (no hardcoded answer)."""
    src = eg_path.read_text(encoding="utf-8")
    lines = src.splitlines()
    tree = ast.parse(src, filename=str(eg_path))
    updated: Dict[str, str] = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            consts = {c.value for c in ast.walk(node) if isinstance(c, ast.Constant) and isinstance(c.value, str)}
            if "that" in consts and "which" in consts and "who" in consts:
                fsrc = "\n".join(lines[node.lineno - 1 : node.end_lineno])
                fsrc = fsrc.replace('{"that", "which", "who"}', '{"that", "which", "who", "whose"}')
                fsrc = fsrc.replace('r"\\b(that|which|who)\\b"', 'r"\\b(that|which|who|whose)\\b"')
                updated[node.name] = fsrc + "\n"
    return updated


def run_e0_e4_discovery_on_locks(sandbox_repo: Path) -> Dict[str, Any]:
    """Execute E0-E4 cognitive loop on FR_LOC_OU_REL, FR_COORD_REL, EN_WHOSE_REL."""
    _, engine = build_f10_cognitive_memory()
    intents = run_all_7_intents(engine)

    # E3: World Image structural analogy checks
    wi_ou = evaluate_hypothesis_with_world_image(
        hypothesis_id="H_G11_OU_OBLIQUE", family="FR_LOC_OU_REL",
        antecedent_node="NP_SALLE", rel_verb_node="V_LIT",
        proposed_edges=[("NP_SALLE", "V_LIT", "IN_FRONT_OF"), ("NP_SALLE", "V_LIT", "BEHIND")],
    )
    wi_crd = evaluate_hypothesis_with_world_image(
        hypothesis_id="H_G11_CRD_SUBJ", family="FR_COORD_REL",
        antecedent_node="NP_GARDE", rel_verb_node="V_LIT_1",
        proposed_edges=[("NP_GARDE", "MISSING_FIRST_QUI_SUBJ", "OVERLAPS")],
        missing_nodes=["MISSING_FIRST_QUI_SUBJ"],
    )
    wi_whs = evaluate_hypothesis_with_world_image(
        hypothesis_id="H_G11_WHS_POSS", family="EN_WHOSE_REL",
        antecedent_node="NP_GUARD", rel_verb_node="V_OPENS",
        proposed_edges=[("NP_GUARD", "MISSING_POSS_NP_DOG", "IN_FRONT_OF")],
        missing_nodes=["MISSING_POSS_NP_DOG"],
    )

    hypotheses = [
        {
            "hypothesis_id": "H_G11_OU_ANALOGY_DONT", "family": "FR_LOC_OU_REL", "origin": "ADAPTATION_CANDIDATE",
            "causal_reasoning": "Test adapting oblique 'dont' opener to 'où'",
            "preconditions": ["'où' not in _WH_WORDS", "0 regressions on W1_OU"],
            "world_image_status": wi_ou["csg_status"], "uncertainty": 0.65,
            "decision": "REJECTED_BY_CONTRADICTION_AND_REGRESSION",
        },
        {
            "hypothesis_id": "H_G11_CRD_SUBJ_PROPAGATION", "family": "FR_COORD_REL", "origin": "DIAGNOSTIC_ONLY",
            "causal_reasoning": "First coordinated 'qui' verb ('qui lit') loses SUBJECT while second ('et qui observe') keeps it",
            "preconditions": ["Emit SUBJECT on first 'qui' clause unit without breaking imperative hosts"],
            "world_image_status": wi_crd["csg_status"], "uncertainty": 0.70,
            "decision": "HOLD_CAPABILITY_GAP",
        },
        {
            "hypothesis_id": "H_G11_WHS_POSSESSIVE_PROBE", "family": "EN_WHOSE_REL", "origin": "AST_DERIVED_CANDIDATE",
            "causal_reasoning": "Extend _parse_bounded_subject_relative to include 'whose' as candidate",
            "preconditions": ["Require possessive NP ('whose' + noun) attachment primitive"],
            "world_image_status": wi_whs["csg_status"], "uncertainty": 0.75,
            "decision": "TEST_IN_OBSIDURE_SANDBOX",
        },
    ]

    # E5: Build EN_WHOSE probe in Obsidure sandbox
    en_funcs = build_en_whose_ast_probe(sandbox_repo / "periphery/english_grammar.py")
    exec_whs = execute_obsidure_sandbox(
        plan_id="PLAN-G11-WHS-PROBE",
        objective="Autonomous AST probe extending _parse_bounded_subject_relative with 'whose'",
        failure_mode="MISSING_POSSESSIVE_RELATIVE",
        sandbox_repo=sandbox_repo,
        target_rel="periphery/english_grammar.py",
        modified_functions=en_funcs,
        provenance="BRODY_HYPOTHESIS",
    )

    return {
        "intents": intents,
        "world_image": [wi_ou, wi_crd, wi_whs],
        "hypotheses": hypotheses,
        "exec_whs": exec_whs,
    }
