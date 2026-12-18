"""P3: Isolated Brody <-> World Image Structural Bridge (non-sovereign, read-only, KX108_ONLY).

Fallback natif : brody.graph.native_csg (sans dépendance externe world_image).
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, List

OBSIDIA_BRODY = Path(r"C:\Users\Aubin\source\obsidia-brody")
WORLD_IMAGE_REPO = Path.home() / "Desktop" / "OBSIDIA_WORLDS" / "brody-world-physique-image"

# T05B: use the existing local WORLD implementation.
from brody.world import contextual_scene_graph_p165c as _csg_ext

_EXTERNAL_CSG = False
_EXTERNAL_M41 = False

try:
    from app.world_model import (
        WorldHypothesisSet,
        WorldMaterialRef,
        WorldStateHypothesis,
    )
    _EXTERNAL_M41 = True
except ImportError:
    WorldHypothesisSet = None
    WorldMaterialRef = None
    WorldStateHypothesis = None

# Native fallback — always available
from brody.graph.native_csg import (  # noqa: E402
    build_scene_node as _native_node,
    build_scene_edge as _native_edge,
    assess_scene as _native_assess,
    CsgAssessment,
)


def evaluate_hypothesis_with_world_image(
    *,
    hypothesis_id: str,
    family: str,
    antecedent_node: str,
    rel_verb_node: str,
    proposed_edges: List[tuple[str, str, str]],
    missing_nodes: List[str] | None = None,
) -> Dict[str, Any]:
    """Project a Brody structural hypothesis into World Image (contextual_scene_graph_p165c + M41).

    World Image checks structural consistency (contradictions / dangling edges).
    It NEVER replaces Brody's grammar parser, NEVER imposes an interpretation, and NEVER mutates KX108.
    """
    missing = set(missing_nodes or [])

    if _csg_ext is not None:
        nodes = [_csg_ext.node(n) for n in (antecedent_node, rel_verb_node) if n not in missing]
        edges = [_csg_ext.edge(a, b, rel, source="SIMULATED", evidence=[hypothesis_id]) for a, b, rel in proposed_edges]
        assessment = _csg_ext.assess(nodes, edges)
        csg_status = assessment.get("status") if isinstance(assessment, dict) else assessment.status
        contradictions = (assessment.get("contradictions", []) if isinstance(assessment, dict)
                          else assessment.contradictions)
    else:
        # Native fallback (brody.graph.native_csg) — no external dependency
        nat_nodes = [_native_node(n) for n in (antecedent_node, rel_verb_node) if n not in missing]
        nat_edges = [_native_edge(a, b, rel, source="NATIVE_CSG_FALLBACK", evidence=[hypothesis_id])
                     for a, b, rel in proposed_edges]
        nat_assessment: CsgAssessment = _native_assess(nat_nodes, nat_edges)
        csg_status = nat_assessment.status
        contradictions = nat_assessment.contradictions

    if _csg_ext is not None:
        scene_assessment = assessment
    else:
        scene_assessment = {
            "status": nat_assessment.status,
            "contradictions": nat_assessment.contradictions,
        }

    m41_id = None
    m41_payload = None
    m41_status = "HOLD_NATIVE_M41_IMPORT_REQUIRED"

    if _EXTERNAL_M41 and WorldHypothesisSet is not None:
        mat = WorldMaterialRef(
            ref_kind="g8.hypothesis",
            ref_id=hypothesis_id,
            source_label=family,
        )
        hyp = WorldStateHypothesis(
            hypothesis_kind="STATE_OF_PRESUMED_REFERENT",
            presumed_referent_ref=mat,
            material_refs=(mat,),
            modality_label="g8.structural_graph",
        )
        hyp_alt = WorldStateHypothesis(
            hypothesis_kind="REFERENT_IDENTITY",
            presumed_referent_ref=mat,
            material_refs=(mat,),
            modality_label="g8.alternative_hold",
        )
        hset = WorldHypothesisSet(subject_ref=mat, members=(hyp, hyp_alt))
        m41_id = getattr(hset, "hypothesis_set_id", None)
        m41_status = "HYPOTHESIS_SET_CONSTRUCTED"

        if callable(getattr(hset, "to_dict", None)):
            m41_payload = hset.to_dict()
        else:
            from dataclasses import is_dataclass, asdict

            if is_dataclass(hset):
                m41_payload = asdict(hset)
            else:
                m41_status = (
                    "HYPOTHESIS_SET_CONSTRUCTED"
                    "_SERIALIZATION_UNAVAILABLE"
                )
    else:
        m41_id = None

    return {
        "hypothesis_id": hypothesis_id,
        "family": family,
        "world_image_module": (
            "brody.world.contextual_scene_graph_p165c"
            if _csg_ext is not None
            else "brody.graph.native_csg"
        ),
        "scene_assessment": scene_assessment,
        "source_kind": "SIMULATED",
        "epistemic_status": "STRUCTURAL_HYPOTHESIS",
        "physical_observation": False,
        "metric_depth_proven": False,
        "unique_identity_proven": False,
        "advisory_only": True,
        "decision_authority": "KX108_ONLY",
        "emits_act": False,
        "memory_write": False,
        "csg_status": csg_status,
        "contradictions": contradictions,
        "reason": "NONE" if not contradictions else str(contradictions[0]),
        "m41_set_id": m41_id,
        "m41_status": m41_status,
        "m41_hypothesis_set": m41_payload,
        "admissible": csg_status == "SCENE_CANDIDATE",
        "decision": "ADMITTED_FOR_SANDBOX" if csg_status == "SCENE_CANDIDATE" else f"REJECTED_OR_HOLD_{csg_status}",
    }


def evaluate_multimodal_scene(
    left,
    right,
    edges,
):
    """Connect existing P165-B signatures to existing P165-C.

    The native producer must supply complete scene nodes and
    observations. No measurements or relationships are fabricated.
    """

    import copy

    from brody.world.contextual_scene_graph_p165c import (
        fuse_scene,
    )

    if not isinstance(left, dict) or not isinstance(right, dict):
        raise TypeError("TYPED_SCENE_NODES_REQUIRED")

    required = {"id", "observations", "frame", "time_id"}

    if not required.issubset(left) or not required.issubset(right):
        raise ValueError("INCOMPLETE_SCENE_NODE")

    if not isinstance(edges, (list, tuple)):
        raise TypeError("TYPED_SCENE_EDGES_REQUIRED")

    result = fuse_scene(
        copy.deepcopy(left),
        copy.deepcopy(right),
        copy.deepcopy(list(edges)),
    )

    return {
        "scene_fusion": result,
        "source_kind": "INPUT_SCENE_CANDIDATE",
        "physical_observation_verified": False,
        "unique_identity_proven": False,
        "metric_depth_proven": False,
        "advisory_only": True,
        "decision_authority": "KX108_ONLY",
        "emits_act": False,
        "memory_write": False,
    }


def parse_and_evaluate_spatial_query(query: str) -> Dict[str, Any] | None:
    """Parse a natural language spatial query and evaluate it with World Image CSG + M41."""
    import re
    m = re.search(
        r"(?:scène spatiale|analyse spatiale|position spatiale|évaluation spatiale)\s*:\s*(?:l[\'\s]|la\s+|le\s+|les\s+|the\s+)?(\w+)\s+(?:est\s+)?(devant|derrière|occulte|in_front_of|behind|occludes)\s+(?:l[\'\s]|la\s+|le\s+|les\s+|the\s+)?(\w+)",
        query,
        re.IGNORECASE,
    )
    if not m:
        return None
    obj1 = m.group(1).lower()
    rel_raw = m.group(2).lower()
    obj2 = m.group(3).lower()

    rel_map = {
        "devant": "IN_FRONT_OF",
        "in_front_of": "IN_FRONT_OF",
        "derrière": "BEHIND",
        "behind": "BEHIND",
        "occulte": "OCCLUDES",
        "occludes": "OCCLUDES",
    }
    rel = rel_map.get(rel_raw, "UNKNOWN")
    return evaluate_hypothesis_with_world_image(
        hypothesis_id=f"SPATIAL_{obj1}_{obj2}",
        family="spatial_scene_graph",
        antecedent_node=obj1,
        rel_verb_node=obj2,
        proposed_edges=[(obj1, obj2, rel)],
    )

