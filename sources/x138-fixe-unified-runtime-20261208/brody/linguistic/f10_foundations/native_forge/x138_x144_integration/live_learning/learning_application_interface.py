
"""Local native learning application interface."""

from .governed_learning_execution import (
    invoke_native_learning,
    run_governed_learning_cycle,
    reload_governed_cycle,
)



# F10_T10_5D_PROCEDURAL_EXPERIENCE_OPERATIONS

from .active_procedural_experience import (
    build_executable_experience_context,
    collect_negative_experiences,
    select_procedural_experience,
    construct_from_procedural_experience,
    run_experience_conditioned_learning,
)



# F10_T10_5E_TURN_LEARNING_OPERATIONS

from .normal_turn_learning_feedback import (
    build_normal_turn_learning_context,
    consume_typed_turn_learning_request,
)


def consume_native_learning_request(request):

    if not isinstance(request, dict):
        return {
            "status": "HOLD",
            "reason": "REQUEST_MAPPING_REQUIRED",
        }

    operation = request.get("operation")

    arguments = request.get("arguments", {})

    if not isinstance(arguments, dict):
        return {
            "status": "HOLD",
            "reason": "ARGUMENT_MAPPING_REQUIRED",
        }

    operations = {

        "RUN_GOVERNED_LEARNING_CYCLE":
            run_governed_learning_cycle,

        "INVOKE_NATIVE_LEARNING_PRODUCER":
            invoke_native_learning,

        "RELOAD_GOVERNED_LEARNING_CYCLE":
            reload_governed_cycle,

        "BUILD_EXECUTABLE_EXPERIENCE_CONTEXT":
            build_executable_experience_context,

        "COLLECT_CONTEXTUAL_NEGATIVE_EXPERIENCES":
            collect_negative_experiences,

        "SELECT_PROCEDURAL_EXPERIENCE":
            select_procedural_experience,

        "CONSTRUCT_FROM_PROCEDURAL_EXPERIENCE":
            construct_from_procedural_experience,

        "RUN_EXPERIENCE_CONDITIONED_LEARNING":
            run_experience_conditioned_learning,

        "BUILD_NORMAL_TURN_LEARNING_CONTEXT":
            build_normal_turn_learning_context,

        "CONSUME_TYPED_TURN_LEARNING_REQUEST":
            consume_typed_turn_learning_request,


    }

    if operation not in operations:
        return {
            "status": "HOLD",
            "reason": "UNKNOWN_LEARNING_OPERATION",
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
            "memory_write": False,
            "method_promotion": False,
        }
