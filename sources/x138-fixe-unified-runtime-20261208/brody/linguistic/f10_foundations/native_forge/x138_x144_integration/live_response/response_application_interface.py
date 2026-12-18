
"""Explicit native semantic response application."""

from .native_response_evidence_context import (
    build_native_response_context,
    validate_native_response_context,
)

from .native_semantic_response_planning import (
    build_native_semantic_response_plan,
    prepare_native_realization_inputs,
)



# F10_T10_7B2_NATIVE_FRAME

from .native_frame_response_planning import (
    extract_native_response_frame,
    project_native_frame_relations,
    project_native_response_intent,
    build_native_frame_response_context,
    build_frame_reformulation_plan,
)



# F10_T10_7C1_NATIVE_MORPHOLOGY

from .native_morphological_realization import (
    analyze_native_response_morphology,
    resolve_native_frame_morphology,
    build_morphologically_resolved_plan,
    realize_native_semantic_plan,
    realize_native_frame_response,
)



# F10_T10_7C2_JOINT_MORPHOLOGY

from .native_joint_morphological_realization import (
    evaluate_native_nominal_contract,
    evaluate_native_joint_subject,
    evaluate_native_time_aspect,
    build_joint_native_morphology_context,
    build_extended_native_realization_context,
)



# F10_T10_7C3_X72_CLAUSE_REALIZATION
from .native_complex_clause_realization import (
    validate_x72_clause_tree,
    build_native_clause_response_plan,
    realize_native_clause_tree,
    realize_native_clause_response_plan,
    prepare_complex_native_frame_context,
)



# F10_T10_7D_RESPONSE_PRECEDENCE
from .native_response_precedence import (
    qualify_native_surface,
    qualify_native_semantic_plan,
    qualify_native_complex_plan,
    select_native_response,
    build_normal_turn_response_selection,
)



# F10_T10_7E_FINAL_CLOSURE_OPERATIONS
from .native_final_response_closure import (
    observe_native_precedence,
    build_native_turn_evidence_inventory,
    validate_final_response_closure,
)


def consume_native_response_request(request):

    if not isinstance(request, dict):
        return {
            "status": "HOLD",
            "reason": "REQUEST_MAPPING_REQUIRED",
        }

    operations = {

        "BUILD_NATIVE_RESPONSE_CONTEXT":
            build_native_response_context,

        "VALIDATE_NATIVE_RESPONSE_CONTEXT":
            validate_native_response_context,

        "BUILD_NATIVE_SEMANTIC_RESPONSE_PLAN":
            build_native_semantic_response_plan,

        "PREPARE_NATIVE_REALIZATION_INPUTS":
            prepare_native_realization_inputs,

        "EXTRACT_NATIVE_RESPONSE_FRAME":
            extract_native_response_frame,

        "PROJECT_NATIVE_FRAME_RELATIONS":
            project_native_frame_relations,

        "PROJECT_NATIVE_RESPONSE_INTENT":
            project_native_response_intent,

        "BUILD_NATIVE_FRAME_RESPONSE_CONTEXT":
            build_native_frame_response_context,

        "BUILD_FRAME_REFORMULATION_PLAN":
            build_frame_reformulation_plan,

        "ANALYZE_NATIVE_RESPONSE_MORPHOLOGY":
            analyze_native_response_morphology,

        "RESOLVE_NATIVE_FRAME_MORPHOLOGY":
            resolve_native_frame_morphology,

        "BUILD_MORPHOLOGICALLY_RESOLVED_PLAN":
            build_morphologically_resolved_plan,

        "REALIZE_NATIVE_SEMANTIC_PLAN":
            realize_native_semantic_plan,

        "REALIZE_NATIVE_FRAME_RESPONSE":
            realize_native_frame_response,

        "EVALUATE_NATIVE_NOMINAL_CONTRACT":
            evaluate_native_nominal_contract,

        "EVALUATE_NATIVE_JOINT_SUBJECT":
            evaluate_native_joint_subject,

        "EVALUATE_NATIVE_TIME_ASPECT":
            evaluate_native_time_aspect,

        "BUILD_JOINT_NATIVE_MORPHOLOGY_CONTEXT":
            build_joint_native_morphology_context,

        "BUILD_EXTENDED_NATIVE_REALIZATION_CONTEXT":
            build_extended_native_realization_context,

        "VALIDATE_X72_CLAUSE_TREE":
            validate_x72_clause_tree,

        "BUILD_NATIVE_CLAUSE_RESPONSE_PLAN":
            build_native_clause_response_plan,

        "REALIZE_NATIVE_CLAUSE_TREE":
            realize_native_clause_tree,

        "REALIZE_NATIVE_CLAUSE_RESPONSE_PLAN":
            realize_native_clause_response_plan,

        "PREPARE_COMPLEX_NATIVE_FRAME_CONTEXT":
            prepare_complex_native_frame_context,

        "QUALIFY_NATIVE_SURFACE":
            qualify_native_surface,

        "QUALIFY_NATIVE_SEMANTIC_PLAN":
            qualify_native_semantic_plan,

        "QUALIFY_NATIVE_COMPLEX_PLAN":
            qualify_native_complex_plan,

        "SELECT_NATIVE_RESPONSE":
            select_native_response,

        "BUILD_NORMAL_TURN_RESPONSE_SELECTION":
            build_normal_turn_response_selection,

        "OBSERVE_NATIVE_PRECEDENCE":
            observe_native_precedence,

        "BUILD_NATIVE_TURN_EVIDENCE_INVENTORY":
            build_native_turn_evidence_inventory,

        "VALIDATE_FINAL_RESPONSE_CLOSURE":
            validate_final_response_closure,



    }

    operation = request.get("operation")

    arguments = request.get("arguments", {})

    if (
        operation not in operations
        or not isinstance(arguments, dict)
    ):
        return {
            "status": "HOLD",
            "reason": "NATIVE_RESPONSE_REQUEST_INVALID",
            "decision_authority": "KX108_ONLY",
        }

    try:

        return operations[operation](**arguments)

    except Exception as exc:

        return {
            "status": "HOLD",
            "reason": type(exc).__name__,
            "detail": str(exc)[:2048],
            "decision_authority": "KX108_ONLY",
            "execution_authorized": False,
            "verified_fact": False,
            "memory_write": False,
            "method_promotion": False,
        }
