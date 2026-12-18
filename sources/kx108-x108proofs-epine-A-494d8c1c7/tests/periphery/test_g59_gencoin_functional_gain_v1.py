
from periphery.agents.gencoin_functional_gain_v1 import validate_functional_gain


def row(identifier, expected, observed, duration=1.0):
    return {
        "id": identifier,
        "expected": expected,
        "observed": observed,
        "elapsed_ms": duration,
    }


def test_valid_improvement():
    result = validate_functional_gain(
        [row("a", "YES", "NO")],
        [row("a", "YES", "YES")],
    )
    assert result["status"] == "CANDIDATE_ONLY"
    assert result["net_correctness_gain"] == 1
    assert result["mint_allowed"] is False
    assert result["execution_independently_authenticated"] is False


def test_regression_is_reported_not_hidden():
    result = validate_functional_gain(
        [row("a", "YES", "YES")],
        [row("a", "YES", "NO")],
    )
    assert result["net_correctness_gain"] == -1


def test_reference_change_denied():
    result = validate_functional_gain(
        [row("a", "YES", "YES")],
        [row("a", "NO", "NO")],
    )
    assert result["status"] == "LOCAL_HOLD"


def test_action_case_mismatch_denied():
    result = validate_functional_gain(
        [row("a", "YES", "YES")],
        [row("b", "YES", "YES")],
    )
    assert result["status"] == "LOCAL_HOLD"


def test_nan_denied():
    result = validate_functional_gain(
        [row("a", "YES", "YES")],
        [row("a", "YES", "YES", float("nan"))],
    )
    assert result["status"] == "LOCAL_HOLD"


def test_duplicate_denied():
    result = validate_functional_gain(
        [row("a", "YES", "YES"), row("a", "YES", "YES")],
        [row("a", "YES", "YES"), row("b", "YES", "YES")],
    )
    assert result["status"] == "LOCAL_HOLD"


def test_economic_injection_denied():
    altered = row("a", "YES", "YES")
    altered["economic_value_eur"] = 100
    result = validate_functional_gain(
        [row("a", "YES", "YES")],
        [altered],
    )
    assert result["status"] == "LOCAL_HOLD"


def test_mint_injection_denied():
    altered = row("a", "YES", "YES")
    altered["mint_allowed"] = True
    result = validate_functional_gain(
        [row("a", "YES", "YES")],
        [altered],
    )
    assert result["status"] == "LOCAL_HOLD"
