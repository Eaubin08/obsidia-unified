
"""Explicit local native Obsidure application interface."""

from .generic_native_obsidure import (

    build_native_semantic_request,

    compile_native_semantic_request,

    construct_native_repair_candidate,

    build_generic_obsidure_candidate,
)



# F10_T10_6B_STRUCTURAL_DIAGNOSIS

from .structural_semantic_diagnosis import (

    diagnose_structural_repair,

    build_reference_bound_repair_request,

    construct_reference_bound_repair,
)



# F10_T10_6C1_VERIFICATION_CONTRACT

from .independent_verification_contract import (
    build_independent_verification_request,
    reconcile_independent_verification_receipt,
)



# F10_T10_6C2_NATIVE_VERIFIER

from .native_verifier_runtime import (
    run_native_static_verification,
    prepare_behavioral_verification,
)



# F10_T10_6C3_ISOLATED_BEHAVIORAL

from .isolated_behavioral_verification import (
    run_isolated_behavioral_verification,
)



# F10_T10_6D_REPAIR_LEARNING_FEEDBACK

from .native_repair_learning_feedback import (
    classify_repair_verification,
    record_repair_feedback,
    prepare_negative_repair_experience,
    run_native_repair_feedback_cycle,
    reload_repair_feedback,
)



# F10_T10_6E_UNIFIED_REPAIR_OPERATIONS

from .unified_brody_obsidure_runtime import (
    prepare_normal_turn_repair_context,
    build_unified_repair_contract,
    run_unified_native_repair,
    reload_unified_repair_context,
)


def consume_native_obsidure_request(request):

    if not isinstance(request, dict):

        return {

            "status": "HOLD",

            "reason": "REQUEST_MAPPING_REQUIRED",
        }

    operations = {

        "BUILD_NATIVE_SEMANTIC_REQUEST":
            build_native_semantic_request,

        "COMPILE_NATIVE_SEMANTIC_REQUEST":
            compile_native_semantic_request,

        "CONSTRUCT_NATIVE_REPAIR_CANDIDATE":
            construct_native_repair_candidate,

        "BUILD_GENERIC_OBSIDURE_CANDIDATE":
            build_generic_obsidure_candidate,

        "DIAGNOSE_STRUCTURAL_REPAIR":
            diagnose_structural_repair,

        "BUILD_REFERENCE_BOUND_REPAIR_REQUEST":
            build_reference_bound_repair_request,

        "CONSTRUCT_REFERENCE_BOUND_REPAIR":
            construct_reference_bound_repair,

        "BUILD_INDEPENDENT_VERIFICATION_REQUEST":
            build_independent_verification_request,

        "RECONCILE_INDEPENDENT_VERIFICATION_RECEIPT":
            reconcile_independent_verification_receipt,

        "RUN_NATIVE_STATIC_VERIFICATION":
            run_native_static_verification,

        "PREPARE_BEHAVIORAL_VERIFICATION":
            prepare_behavioral_verification,

        "RUN_ISOLATED_BEHAVIORAL_VERIFICATION":
            run_isolated_behavioral_verification,

        "CLASSIFY_REPAIR_VERIFICATION":
            classify_repair_verification,

        "RECORD_REPAIR_FEEDBACK":
            record_repair_feedback,

        "PREPARE_NEGATIVE_REPAIR_EXPERIENCE":
            prepare_negative_repair_experience,

        "RUN_NATIVE_REPAIR_FEEDBACK_CYCLE":
            run_native_repair_feedback_cycle,

        "RELOAD_REPAIR_FEEDBACK":
            reload_repair_feedback,

        "PREPARE_NORMAL_TURN_REPAIR_CONTEXT":
            prepare_normal_turn_repair_context,

        "BUILD_UNIFIED_REPAIR_CONTRACT":
            build_unified_repair_contract,

        "RUN_UNIFIED_NATIVE_REPAIR":
            run_unified_native_repair,

        "RELOAD_UNIFIED_REPAIR_CONTEXT":
            reload_unified_repair_context,






    }

    operation = request.get("operation")

    arguments = request.get("arguments", {})

    if operation not in operations:

        return {

            "status": "HOLD",

            "reason": "UNKNOWN_OBSIDURE_OPERATION",

            "decision_authority": "KX108_ONLY",
        }

    if not isinstance(arguments, dict):

        return {

            "status": "HOLD",

            "reason": "ARGUMENT_MAPPING_REQUIRED",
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

            "canonical_write": False,

            "memory_write": False,

            "method_promotion": False,
        }
