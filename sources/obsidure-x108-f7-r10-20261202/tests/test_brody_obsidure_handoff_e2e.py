from apps.obsidia_api.brody_real_response_pipeline import (
    run_brody_real_response_pipeline,
)


def _run(message):
    result = run_brody_real_response_pipeline(message)
    pre = result["pre_reasoning_snapshot"]
    qualification = pre["unknown_qualification"]

    assert pre["decision_authority"] == "KX108_ONLY"
    assert pre["emits_act"] is False
    assert pre["memory_write"] is False

    return result, pre, qualification


def test_debug_reference_reaches_governed_candidate():
    result, pre, qualification = _run(
        "traceback pytest sur "
        "periphery/math_core/omega_space.py : AssertionError"
    )

    assert pre["intent"] == "code_debug"
    assert qualification["verified_technical_references"] == [
        "periphery/math_core/omega_space.py"
    ]
    assert qualification["unresolved_unknowns"] == []
    assert result["repair_route_status"] == "REPAIR_REQUEST_EMITTED"
    assert result["repair_request"] is not None


def test_unresolved_symbol_prevents_repair_candidate():
    result, pre, qualification = _run(
        "traceback pytest sur "
        "periphery/math_core/omega_space.py florvaxium"
    )

    assert pre["intent"] == "code_debug"
    assert "florvaxium" in qualification["unresolved_unknowns"]
    assert result["repair_route_status"] == "C276_CANDIDATE_NOT_READY"
    assert result["repair_request"] is None


def test_non_debug_remains_response_only():
    result, pre, qualification = _run(
        "ou on en est sur le projet"
    )

    assert pre["intent"] == "pure_response"
    assert qualification["verified_technical_references"] == []
    assert result["repair_route_status"] == (
        "NO_ACTION_CANDIDATE_REQUESTED"
    )
    assert result["repair_request"] is None


def test_unknown_target_is_not_invented():
    result, pre, qualification = _run(
        "corrige florvaxium"
    )

    assert qualification["verified_technical_references"] == []
    assert "florvaxium" in qualification["unresolved_unknowns"]
    assert result["repair_request"] is None
