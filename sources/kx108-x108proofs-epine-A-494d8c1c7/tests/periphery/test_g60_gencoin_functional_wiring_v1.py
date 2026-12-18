
from types import SimpleNamespace

from periphery.agents import gencoin_value_agent as agent


def row(identifier, expected, observed):
    return {
        "id": identifier,
        "expected": expected,
        "observed": observed,
        "elapsed_ms": 1.0,
    }


def native_stub(*args):
    packet = SimpleNamespace(
        extra_metrics={
            "mint_allowed": False,
            "economic_ok": False,
        }
    )
    return {
        "status": "CANDIDATE_ONLY",
        "agent_id": "gencoin_value_agent_v1",
        "packet": packet,
        "mint_allowed": False,
        "economic_value_certified": False,
    }


def invoke(before, after):
    return agent.run_with_functional_gain(
        object(), object(), {}, "unused",
        before, after,
    )


def test_functional_gain_consumed(monkeypatch):
    monkeypatch.setattr(agent, "run_with_measured_work", native_stub)

    result = invoke(
        [row("a", "YES", "NO")],
        [row("a", "YES", "YES")],
    )

    assert result["status"] == "CANDIDATE_ONLY"
    assert result["functional_gain"]["net_correctness_gain"] == 1
    assert result["packet"].extra_metrics["mint_allowed"] is False
    assert (
        result["packet"].extra_metrics[
            "functional_execution_independently_authenticated"
        ] is False
    )


def test_invalid_reference_fails_before_native(monkeypatch):
    def forbidden(*args):
        raise AssertionError("NATIVE_MUST_NOT_EXECUTE")

    monkeypatch.setattr(agent, "run_with_measured_work", forbidden)

    result = invoke(
        [row("a", "YES", "YES")],
        [row("a", "NO", "NO")],
    )

    assert result["status"] == "LOCAL_HOLD"
    assert result["agent_executed"] is False


def test_injected_value_denied(monkeypatch):
    def forbidden(*args):
        raise AssertionError("NATIVE_MUST_NOT_EXECUTE")

    monkeypatch.setattr(agent, "run_with_measured_work", forbidden)

    altered = row("a", "YES", "YES")
    altered["economic_value_eur"] = 500

    result = invoke(
        [row("a", "YES", "YES")],
        [altered],
    )

    assert result["status"] == "LOCAL_HOLD"


def test_native_refusal_propagated(monkeypatch):
    monkeypatch.setattr(
        agent,
        "run_with_measured_work",
        lambda *args: {
            "status": "LOCAL_HOLD",
            "reason": "JOURNAL_MISMATCH",
        },
    )

    result = invoke(
        [row("a", "YES", "NO")],
        [row("a", "YES", "YES")],
    )

    assert result["status"] == "LOCAL_HOLD"
    assert result["reason"] == "NATIVE:JOURNAL_MISMATCH"


def test_economic_guard_denied(monkeypatch):
    def unsafe(*args):
        return {
            "status": "CANDIDATE_ONLY",
            "agent_id": "fake",
            "packet": SimpleNamespace(
                extra_metrics={
                    "mint_allowed": True,
                    "economic_ok": True,
                }
            ),
        }

    monkeypatch.setattr(agent, "run_with_measured_work", unsafe)

    result = invoke(
        [row("a", "YES", "NO")],
        [row("a", "YES", "YES")],
    )

    assert result["status"] == "LOCAL_HOLD"
    assert result["reason"] == "ECONOMIC_BOUNDARY_FAILED"


def test_regression_is_not_hidden(monkeypatch):
    monkeypatch.setattr(agent, "run_with_measured_work", native_stub)

    result = invoke(
        [row("a", "YES", "YES")],
        [row("a", "YES", "NO")],
    )

    assert result["functional_gain"]["net_correctness_gain"] == -1
    assert result["mint_allowed"] is False
